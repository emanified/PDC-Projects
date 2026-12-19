"""
Chapter 5 Project, part 2: thread pool or process pool?
-------------------------------------------------------
Runs a waiting job (I/O-bound) and a calculating job (CPU-bound) one by one,
with ThreadPoolExecutor and with ProcessPoolExecutor. Then shows the Future
methods, and how asyncio hands blocking work to an executor.

Run:  python executor_comparison.py
"""
import asyncio
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

WORKERS = 4
JOBS = 8


def download_ticket(n):
    """I/O-bound: only waits, as if for a network."""
    time.sleep(0.3)
    return n


def count_primes(limit):
    """CPU-bound: only calculates."""
    return sum(all(n % d for d in range(2, int(n ** 0.5) + 1))
               for n in range(2, limit))


def timed(run):
    start = time.perf_counter()
    result = run()
    return time.perf_counter() - start, result


def compare(title, job, inputs, threads, processes):
    t_seq, expected = timed(lambda: [job(i) for i in inputs])
    print(f"\n{title}\n   one by one   {t_seq:.2f}s")
    for name, pool in (("thread pool", threads), ("process pool", processes)):
        t, result = timed(lambda: list(pool.map(job, inputs)))
        assert result == expected
        print(f"   {name:<12} {t:.2f}s ({t_seq / t:.1f}x)")


def show_future_methods():
    print("\nFuture methods (a pool with one worker)")
    with ThreadPoolExecutor(max_workers=1) as pool:
        first = pool.submit(download_ticket, 1)
        second = pool.submit(download_ticket, 2)      # has to queue
        time.sleep(0.1)
        print(f"   first  running={first.running()} done={first.done()}")
        print(f"   second cancel={second.cancel()} (it had not started)")
        print(f"   first  result={first.result()} done={first.done()}")
        assert second.cancelled()


async def asyncio_with_executor(pool):
    """A blocking function would freeze the event loop, so it is offloaded."""
    loop = asyncio.get_running_loop()
    work = loop.run_in_executor(pool, download_ticket, 7)
    ticks = 0
    while not work.done():
        ticks += 1
        await asyncio.sleep(0.05)
    print(f"\nasyncio + executor: got ticket {await work}, "
          f"the loop ticked {ticks} times while waiting")
    assert ticks > 1


def main():
    with ThreadPoolExecutor(WORKERS) as threads, \
            ProcessPoolExecutor(WORKERS) as processes:
        list(processes.map(abs, range(WORKERS * 4)))  # start workers first
        compare("I/O-bound: download tickets", download_ticket,
                range(JOBS), threads, processes)
        compare("CPU-bound: count primes", count_primes,
                [150_000] * JOBS, threads, processes)
        asyncio.run(asyncio_with_executor(threads))
    show_future_methods()


if __name__ == "__main__":
    main()
