"""
Chapter 4 Project: Heat Map Simulation with MPI
-----------------------------------------------
A metal plate with two hot spots cools down. The plate is cut into blocks,
one per process, and neighbours swap their edges after every step.

  * bcast       -> rank 0 shares the simulation settings
  * scatter     -> rank 0 hands one block of the plate to each process
  * topology    -> processes are arranged in a 2D Cartesian grid
  * Sendrecv    -> point-to-point edge swap that cannot deadlock
  * reduce      -> total heat, coldest and hottest cell
  * alltoall    -> cells are regrouped by temperature band
  * gather      -> rank 0 collects the blocks into the final plate
  * Barrier     -> a fair starting line for the timer

Run:  mpiexec -n 4 python heat_map.py [plate size]
"""
import sys

import numpy as np
from mpi4py import MPI


def make_plate(n):
    plate = np.full((n, n), 20.0)
    plate[n // 8: n // 3, n // 8: n // 3] = 100.0
    plate[n // 2: 3 * n // 4, n // 2: 7 * n // 8] = 70.0
    return plate


def diffuse(u, alpha):
    """One time step. u has a border of 1 extra cell on every side."""
    centre = u[1:-1, 1:-1]
    around = u[:-2, 1:-1] + u[2:, 1:-1] + u[1:-1, :-2] + u[1:-1, 2:]
    return centre + alpha * (around - 4 * centre)


def swap(cart, edge, dest, source, own_edge):
    """Send one edge and receive the opposite one. At the rim of the plate
    there is no neighbour (PROC_NULL), so our own edge is kept: no heat
    leaves the plate."""
    received = own_edge.copy()
    cart.Sendrecv(edge.copy(), dest=dest, recvbuf=received, source=source)
    return received


def fill_border(cart, u):
    north, south = cart.Shift(0, 1)
    west, east = cart.Shift(1, 1)
    u[0, 1:-1] = swap(cart, u[-2, 1:-1], south, north, u[1, 1:-1])
    u[-1, 1:-1] = swap(cart, u[1, 1:-1], north, south, u[-2, 1:-1])
    u[1:-1, 0] = swap(cart, u[1:-1, -2], east, west, u[1:-1, 1])
    u[1:-1, -1] = swap(cart, u[1:-1, 1], west, east, u[1:-1, -2])


def simulate_parallel(cart, block, steps, alpha):
    u = np.pad(block, 1)
    for _ in range(steps):
        fill_border(cart, u)
        u[1:-1, 1:-1] = diffuse(u, alpha)
    return u[1:-1, 1:-1].copy()


def simulate_serial(plate, steps, alpha):
    for _ in range(steps):
        plate = diffuse(np.pad(plate, 1, mode="edge"), alpha)
    return plate


def count_by_band(comm, block):
    """alltoall: every process sends band k to rank k, so each rank ends up
    owning one temperature band of the whole plate."""
    size = comm.Get_size()
    limits = np.linspace(20, 100, size + 1)[1:-1]
    band_of = np.digitize(block, limits)
    received = comm.alltoall([block[band_of == k] for k in range(size)])
    return len(np.concatenate(received))


def draw(plate, width=32):
    shades = " .:-=+*#%@"
    pick = np.linspace(0, len(plate) - 1, width).astype(int)
    for row in plate[np.ix_(pick[::2], pick)]:
        print("   " + "".join(
            shades[int(np.clip((t - 20) / 80 * 9, 0, 9))] for t in row))


def main():
    comm = MPI.COMM_WORLD
    rank, size = comm.Get_rank(), comm.Get_size()

    settings = None
    if rank == 0:
        n = int(sys.argv[1]) if len(sys.argv) > 1 else 800
        settings = {"n": n, "steps": 300, "alpha": 0.2}
    settings = comm.bcast(settings, root=0)
    steps, alpha = settings["steps"], settings["alpha"]

    dims = MPI.Compute_dims(size, 2)
    cart = comm.Create_cart(dims, periods=[False, False], reorder=False)

    plate = blocks = None
    if rank == 0:
        plate = make_plate(settings["n"])
        blocks = [b for rows in np.array_split(plate, dims[0], axis=0)
                  for b in np.array_split(rows, dims[1], axis=1)]
    block = cart.scatter(blocks, root=0)
    print(f"rank {rank} at grid position {cart.Get_coords(rank)} "
          f"has a block of {block.shape}", flush=True)

    cart.Barrier()
    start = MPI.Wtime()
    block = simulate_parallel(cart, block, steps, alpha)
    cart.Barrier()
    t_parallel = MPI.Wtime() - start

    heat = cart.reduce(block.sum(), op=MPI.SUM, root=0)
    coldest = cart.reduce(block.min(), op=MPI.MIN, root=0)
    hottest = cart.reduce(block.max(), op=MPI.MAX, root=0)
    bands = cart.gather(count_by_band(cart, block), root=0)
    blocks = cart.gather(block, root=0)

    if rank == 0:
        rows = [np.hstack(blocks[r * dims[1]: (r + 1) * dims[1]])
                for r in range(dims[0])]
        result = np.vstack(rows)

        start = MPI.Wtime()
        expected = simulate_serial(plate, steps, alpha)
        t_serial = MPI.Wtime() - start

        print(f"\nPlate {result.shape}, {steps} steps, process grid {dims}")
        draw(result)
        print(f"Coldest / hottest cell : {coldest:.1f} / {hottest:.1f}")
        print(f"Cells per heat band    : {bands} (cold to hot)")
        print(f"Serial time            : {t_serial:.3f}s")
        print(f"Parallel time          : {t_parallel:.3f}s "
              f"({t_serial / t_parallel:.2f}x)")
        assert np.allclose(result, expected), "differs from the serial result!"
        assert np.isclose(heat, plate.sum()), "heat was lost!"
        assert sum(bands) == result.size, "cells were lost!"
        print("Check                  : parallel result matches serial result")


if __name__ == "__main__":
    main()
