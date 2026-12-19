# Exam Results Centre

A process-based parallelism project for Chapter 3. Scanner processes read
answer sheets, checker processes mark them, and the main process prints the
merit list. A second script compares sequential and pool-based grading.

## Chapter 3 concepts used

| Concept | Where it appears |
|---|---|
| Spawning and naming | every worker is a named `Process` |
| Process subclass | `Scanner` and `Checker` override `run()` |
| Background process | `Monitor` is a daemon and ends with the main process |
| Killing a process | `stop_frozen_scanner()` uses `terminate()`, `is_alive()`, `exitcode` |
| Queue | sheets in a `JoinableQueue`, results in a `Queue` |
| Pipe | main sends a roll number, the records office returns the name |
| Lock | screen output |
| RLock | `Tally.add_result()` calls `add_marks()` (nested locking) |
| Semaphore | only 2 marking machines for 3 checkers |
| Event | "answer key released" signal |
| Barrier | all checkers begin together |
| Condition | main sleeps until every sheet is marked |
| Process pool | `apply`, `apply_async`, `map`, `map_async` in `pool_benchmark.py` |

## Run

```powershell
python exam_center.py
python pool_benchmark.py
```

## Results of the benchmark

One run with 8 workers:

| Students | Sequential | Parallel | Speedup |
|---|---|---|---|
| 10 | 0.004 s | 0.005 s | 0.78x |
| 100 | 0.043 s | 0.019 s | 2.22x |
| 1,000 | 0.181 s | 0.055 s | 3.31x |
| 10,000 | 2.180 s | 0.737 s | 2.96x |
| 30,000 | 5.490 s | 1.877 s | 2.93x |

For 10 students the pool is slower: sending the data to other processes costs
more than the grading itself. With more students the work outweighs that cost.

## How it is verified

Each run checks that every sheet was marked exactly once and that the shared
total equals the sum of all marks. The benchmark checks that the parallel
grades equal the sequential ones.
