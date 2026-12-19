# Heat Map Simulation with MPI

A message-passing project for Chapter 4. A metal plate with two hot spots
cools down. The plate is cut into blocks, each process calculates one block,
and neighbours swap their edges after every step.

## Chapter 4 concepts used

| Concept | Where it appears |
|---|---|
| Communicator, rank, size | start of `main()` |
| Broadcast | rank 0 shares the settings |
| Scatter | one block of the plate per process |
| Virtual topology | `Create_cart()` and `Shift()` arrange processes in a grid |
| Point-to-point | `Sendrecv()` swaps the block edges |
| Reduce | total heat, coldest and hottest cell |
| Alltoall | cells regrouped by temperature band |
| Gather | blocks collected into the final plate |
| Barrier | all processes start the timer together |
| Deadlock | `deadlock_demo.py` shows the problem and two fixes |

## Run

`impi-rt` contains the Intel MPI runtime, so no separate MPI install is needed.
From this folder, with the virtual environment activated:

```powershell
pip install -r requirements.txt
..\..\.venv\Library\bin\mpiexec.exe -n 4 python heat_map.py
..\..\.venv\Library\bin\mpiexec.exe -n 2 python deadlock_demo.py
```

Any number of processes works for `heat_map.py`. Tested with 1, 4 and 6.

## Results

One run each on an 800 x 800 plate, 300 steps. The serial time is measured
again in every run, which is why it changes:

| Processes | Serial | Parallel | Speedup |
|---|---|---|---|
| 1 | 8.3 s | 9.0 s | 0.92x |
| 4 | 11.0 s | 6.0 s | 1.82x |
| 6 | 10.4 s | 5.6 s | 1.84x |

The speedup is far below the number of processes: they share one laptop's
memory, and swapping edges takes time as well.

## How it is verified

Rank 0 repeats the simulation serially and checks that both plates are equal,
that no heat was lost and that every cell is in exactly one band.
