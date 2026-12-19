# Exam Results Centre

Chapter 3 project on processes. Scanners put answer sheets on a queue, checkers
take them off and mark them, and at the end the main process prints a merit
list.

```powershell
python exam_center.py
python pool_benchmark.py
```

## What is used where

- **Process subclass, names:** `Scanner` and `Checker`, e.g. `Checker-2`
- **Daemon process:** `Monitor` prints the progress and stops with the program
- **Killing a process:** one scanner is stuck on purpose and gets terminated
- **Queue:** sheets go through a `JoinableQueue`, results through a `Queue`
- **Pipe:** main sends a roll number and gets the student's name back
- **Semaphore:** 3 checkers share 2 marking machines
- **Barrier and Event:** checkers wait for each other, then for the answer key
- **Condition:** main sleeps until all sheets are marked
- **Lock and RLock:** printing, and the shared totals
- **Pool:** `pool_benchmark.py` uses `apply`, `apply_async`, `map`, `map_async`

## Pool vs sequential (8 workers)

| Students | Sequential | Pool | Speedup |
|---|---|---|---|
| 10 | 0.004 s | 0.005 s | 0.78x |
| 100 | 0.043 s | 0.019 s | 2.22x |
| 1,000 | 0.181 s | 0.055 s | 3.31x |
| 10,000 | 2.180 s | 0.737 s | 2.96x |
| 30,000 | 5.490 s | 1.877 s | 2.93x |

With only 10 students the pool is slower, since sending the data to the workers
takes longer than grading it.

The program stops with an error if a sheet gets lost or the totals don't add up.
