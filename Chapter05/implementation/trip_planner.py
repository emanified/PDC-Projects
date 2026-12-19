"""
Chapter 5 Project: Async Trip Planner
-------------------------------------
Plans a trip by asking many slow services at the same time, all in ONE thread.
The services are simulated with asyncio.sleep(), like waiting on a network.

  * Coroutines       -> every service is an async function
  * gather           -> ask all airlines at once, compared with one by one
  * Tasks            -> named tasks, a timeout and a cancellation
  * TaskGroup        -> hotel, car and weather succeed or fail together
  * Future           -> the bank "promises" a payment result
  * Event loop       -> call_soon(), call_later() and loop.time()
  * State machine    -> the booking moves between states S0..S4

Run:  python trip_planner.py          (needs Python 3.11+)
"""
import asyncio
import random
import threading
import time

AIRLINES = {                      # name: (delay in seconds, price)
    "SkyHigh": (0.6, 420),
    "BlueWing": (0.4, 385),
    "AeroFast": (0.8, 450),
    "CloudJet": (0.5, 399),
}


async def get_fare(airline):
    delay, price = AIRLINES[airline]
    await asyncio.sleep(delay)            # other coroutines run meanwhile
    return price, airline


async def find_cheapest_flight():
    print("\n1. Comparing fares (coroutines and gather)")
    start = time.perf_counter()
    one_by_one = [await get_fare(a) for a in AIRLINES]
    t_seq = time.perf_counter() - start

    start = time.perf_counter()
    together = await asyncio.gather(*(get_fare(a) for a in AIRLINES))
    t_async = time.perf_counter() - start

    print(f"   one by one : {t_seq:.2f}s")
    print(f"   gather     : {t_async:.2f}s ({t_seq / t_async:.1f}x faster)")
    assert one_by_one == together
    price, airline = min(together)
    print(f"   cheapest   : {airline} at ${price}")
    return price, airline


async def slow_service(name, delay):
    try:
        await asyncio.sleep(delay)
        return f"{name} answered"
    except asyncio.CancelledError:
        print(f"   {name}: I was cancelled, cleaning up")
        raise


async def control_tasks():
    print("\n2. Controlling tasks (timeout and cancel)")
    try:
        await asyncio.wait_for(slow_service("Old travel site", 10), timeout=0.3)
    except asyncio.TimeoutError:
        print("   Old travel site took too long, skipped")

    task = asyncio.create_task(slow_service("Chat bot", 10), name="chat-bot")
    await asyncio.sleep(0.1)              # let the task start
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)
    print(f"   task {task.get_name()!r}: done={task.done()}, "
          f"cancelled={task.cancelled()}")
    assert task.cancelled()


async def reserve(item, delay, available=True):
    try:
        await asyncio.sleep(delay)
    except asyncio.CancelledError:
        print(f"   {item}: cancelled because another task failed")
        raise
    if not available:
        raise RuntimeError(f"no {item} available")
    print(f"   {item}: reserved")
    return item


async def reserve_extras():
    print("\n3. Reserving extras (TaskGroup)")
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(reserve("sea-view hotel", 0.4))
            group.create_task(reserve("sports car", 0.2, available=False))
    except* RuntimeError as errors:
        print(f"   first try failed: {errors.exceptions[0]}")

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(reserve("city hotel", 0.3)),
                 group.create_task(reserve("small car", 0.2)),
                 group.create_task(reserve("airport pickup", 0.1))]
    return [t.result() for t in tasks]    # the group waited for all of them


async def pay(amount):
    print("\n4. Paying (Future and event loop callbacks)")
    loop = asyncio.get_running_loop()
    start = loop.time()
    promise = loop.create_future()        # empty now, filled in by the bank
    loop.call_later(0.5, promise.set_result, f"PAID-{amount}")
    loop.call_soon(print, "   bank: request received")
    print(f"   result ready yet? {promise.done()}")
    receipt = await promise
    print(f"   receipt {receipt} after {loop.time() - start:.2f}s")
    return receipt


# Booking as a finite state machine. Each state is a coroutine that awaits
# some work and returns the next state. None means the machine stops.
async def s0_start():
    await asyncio.sleep(0.1)
    return s1_hold_seat


async def s1_hold_seat():
    await asyncio.sleep(0.1)
    return random.choice([s2_check_passport, s1_hold_seat])   # seat taken: retry


async def s2_check_passport():
    await asyncio.sleep(0.1)
    return random.choice([s3_confirmed, s4_rejected])


async def s3_confirmed():
    return None


async def s4_rejected():
    return None


async def run_booking(passenger):
    state, path = s0_start, []
    while state is not None:
        path.append(state.__name__)
        state = await state()
    print(f"   {passenger:<6}: {' -> '.join(path)}")
    return path[-1]


async def main():
    print(f"Everything runs in one thread: {threading.current_thread().name}")
    price, airline = await find_cheapest_flight()
    await control_tasks()
    extras = await reserve_extras()
    receipt = await pay(price)
    print("\n5. Booking seats (state machine, three at once)")
    ends = await asyncio.gather(*(run_booking(p) for p in ("Ali", "Sara", "Omar")))

    print("\n----- Trip summary -----")
    print(f"Flight   : {airline} (${price}), {receipt}")
    print(f"Extras   : {', '.join(extras)}")
    print(f"Confirmed: {ends.count('s3_confirmed')} of {len(ends)} passengers")
    assert threading.active_count() == 1, "extra threads were created!"


if __name__ == "__main__":
    asyncio.run(main())
