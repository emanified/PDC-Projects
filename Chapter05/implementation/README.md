# Async Trip Planner

An asynchronous programming project for Chapter 5. It plans a trip by asking
many slow services at once in a single thread. The services are simulated with
`asyncio.sleep()`, so no network is needed.

## Chapter 5 concepts used

| Concept | Where it appears |
|---|---|
| Coroutines, `gather` | all airlines asked at once, compared with one by one |
| Tasks | a named task, a timeout and a cancellation |
| `TaskGroup` | if one reservation fails, the others are cancelled |
| Future | the bank fills in the payment result later |
| Event loop | `call_soon()`, `call_later()`, `time()` |
| Finite state machine | the booking moves through states S0 to S4 |
| `concurrent.futures` | thread pool and process pool in `executor_comparison.py` |
| Future methods | `running()`, `done()`, `cancel()`, `result()` |
| Offloading | `run_in_executor()` keeps the event loop responsive |

## Run

Requires Python 3.11+ (for `TaskGroup`), no extra packages.

```powershell
python trip_planner.py
python executor_comparison.py
```

## Results

One run, 8 jobs and 4 workers:

| Work | One by one | Thread pool | Process pool |
|---|---|---|---|
| I/O-bound (waiting) | 2.40 s | 0.60 s | 0.61 s |
| CPU-bound (primes) | 4.70 s | 4.31 s | 2.53 s |

Threads help when the program waits. For calculations only one thread can run
Python code at a time (the GIL), so separate processes are needed.

## How it is verified

The scripts check that every method gives the same answers, that the task was
really cancelled, and that the planner never created a second thread.
