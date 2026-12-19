"""
Chapter 4 Project, part 2: how the edge swap could deadlock
-----------------------------------------------------------
Two processes swap a number in three ways. The first way would hang forever,
so it is written with Irecv and a timeout that lets us see the problem.

Run:  mpiexec -n 2 python deadlock_demo.py
"""
import sys
import time

import numpy as np
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()


def both_receive_first(other):
    """Each rank waits for a message the other has not sent yet."""
    inbox = np.zeros(1, dtype="i")
    request = comm.Irecv(inbox, source=other, tag=1)
    deadline = time.time() + 1
    while time.time() < deadline:
        if request.Test():
            return "received"
        time.sleep(0.05)
    request.Cancel()
    request.Wait()
    return "DEADLOCK: still waiting after 1s, gave up"


def ordered(other):
    """Fix 1: rank 0 sends first, rank 1 receives first."""
    if rank == 0:
        comm.send(rank * 100, dest=other, tag=2)
        return comm.recv(source=other, tag=2)
    value = comm.recv(source=other, tag=2)
    comm.send(rank * 100, dest=other, tag=2)
    return value


def combined(other):
    """Fix 2: sendrecv does both at once (used in heat_map.py)."""
    return comm.sendrecv(rank * 100, dest=other, source=other)


def main():
    if comm.Get_size() != 2:
        if rank == 0:
            print("Please run with: mpiexec -n 2 python deadlock_demo.py")
        sys.exit(1)
    other = 1 - rank
    for way in (both_receive_first, ordered, combined):
        lines = comm.gather(f"  rank {rank}: {way(other)}", root=0)
        if rank == 0:
            print(way.__name__, *lines, sep="\n", flush=True)


if __name__ == "__main__":
    main()
