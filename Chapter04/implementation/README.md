# Heat Map Simulation

Chapter 4 project on MPI. A metal plate has two hot spots and the heat slowly
spreads. The plate is split into blocks, each process works on one block, and
after every step neighbouring processes swap the edges of their blocks.

```powershell
pip install -r requirements.txt
..\..\.venv\Library\bin\mpiexec.exe -n 4 python heat_map.py
..\..\.venv\Library\bin\mpiexec.exe -n 2 python deadlock_demo.py
```

`mpiexec` comes with the `impi-rt` package, so MPI doesn't have to be installed
separately.

## MPI functions used

- `bcast`: settings go from rank 0 to everyone
- `scatter` / `gather`: hand out the blocks and collect them again
- `Create_cart`, `Shift`: put the processes in a grid and find the neighbours
- `Sendrecv`: swap edges
- `reduce`: total heat, coldest and hottest cell
- `alltoall`: sort the cells by temperature, one band per process
- `Barrier`: start the timer at the same moment

`deadlock_demo.py` shows what happens when both processes wait to receive first,
and two ways to fix it.

## Times (800 x 800 plate, 300 steps)

| Processes | Serial | Parallel | Speedup |
|---|---|---|---|
| 1 | 8.3 s | 9.0 s | 0.92x |
| 4 | 11.0 s | 6.0 s | 1.82x |
| 6 | 10.4 s | 5.6 s | 1.84x |

Going from 4 to 6 processes hardly helps. They all run on one laptop and share
its memory, and the edges still have to be swapped.

Rank 0 also runs the simulation serially and checks that both results match.
