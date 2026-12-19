# Async Trip Planner

Chapter 5 project on asynchronous programming. It plans a trip by asking
airlines, hotels and a bank at the same time, all in one thread. The services
are fake and just wait with `asyncio.sleep()`.

```powershell
python trip_planner.py
python executor_comparison.py
```

Needs Python 3.11 because of `TaskGroup`.

## What `trip_planner.py` does

1. Asks four airlines for a price, first one by one and then with `gather`
2. Skips a slow website with a timeout and cancels a task
3. Books the hotel and car in a `TaskGroup`, where one failure cancels the rest
4. Waits for a payment using a `Future` and event loop callbacks
5. Books seats with a small state machine made of coroutines (S0 to S4)

## Threads or processes?

`executor_comparison.py` runs 8 jobs with 4 workers:

| Job | One by one | Threads | Processes |
|---|---|---|---|
| Waiting (I/O) | 2.40 s | 0.60 s | 0.61 s |
| Counting primes (CPU) | 4.70 s | 4.31 s | 2.53 s |

Threads are fine for waiting. For calculations they barely help because of the
GIL, so processes are the better choice there.
