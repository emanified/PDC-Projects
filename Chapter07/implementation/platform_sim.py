"""
Chapter 7 Project: a tiny serverless platform (a teaching simulation)
---------------------------------------------------------------------
Does in one program what a cloud provider does for AWS Lambda:

  * event-driven       -> functions run only when an event arrives
  * cold / warm start  -> a new instance is slow to start, then it is reused
  * automatic scaling  -> more instances when many events arrive together
  * scale to zero      -> idle instances are removed
  * limits             -> at most MAX_INSTANCES run at the same time
  * pay per use        -> cost depends on run time and memory, not on waiting
"""
import math
import threading
import time
from concurrent.futures import ThreadPoolExecutor

COLD_START = 0.4            # seconds to prepare a new instance
IDLE_TIMEOUT = 3            # seconds before an unused instance is removed
MAX_INSTANCES = 10          # per function
# Example prices in US dollars, only meant for comparing the two models
PRICE_PER_GB_SECOND = 0.0000166667
PRICE_PER_REQUEST = 0.0000002


class Function:
    """One deployed function together with its running instances."""

    def __init__(self, handler, memory_mb):
        self.handler = handler
        self.memory_gb = memory_mb / 1024
        self.lock = threading.Lock()
        self.slots = threading.Semaphore(MAX_INSTANCES)
        self.idle = []                    # time each idle instance was last used
        self.busy = 0
        self.stats = {"calls": 0, "errors": 0, "cold_starts": 0,
                      "most_instances": 0, "cost": 0.0}

    def remove_old_instances(self):       # call with the lock held
        now = time.monotonic()
        self.idle = [t for t in self.idle if now - t < IDLE_TIMEOUT]

    def invoke(self, event, context):
        with self.slots:                  # waits when the limit is reached
            with self.lock:
                self.remove_old_instances()
                cold = not self.idle
                if not cold:
                    self.idle.pop()
                self.busy += 1
                self.stats["calls"] += 1
                self.stats["cold_starts"] += cold
                self.stats["most_instances"] = max(
                    self.stats["most_instances"], self.busy + len(self.idle))
            if cold:
                time.sleep(COLD_START)

            start = time.perf_counter()
            failed = True
            try:
                result = self.handler(event, context)
                failed = False
                return result
            finally:
                billed = math.ceil((time.perf_counter() - start) * 1000) / 1000
                with self.lock:
                    self.busy -= 1
                    self.idle.append(time.monotonic())
                    self.stats["errors"] += failed
                    self.stats["cost"] += (PRICE_PER_REQUEST + billed
                                           * self.memory_gb * PRICE_PER_GB_SECOND)

    def report(self):
        with self.lock:
            self.remove_old_instances()
            return {**self.stats, "instances_now": self.busy + len(self.idle)}


class Platform:
    def __init__(self):
        self.functions = {}
        self.triggers = {}                # event name -> function names
        self.background = ThreadPoolExecutor(max_workers=32)

    def deploy(self, handler, memory_mb=128, trigger=None):
        self.functions[handler.__name__] = Function(handler, memory_mb)
        if trigger:
            self.triggers.setdefault(trigger, []).append(handler.__name__)

    def invoke(self, name, event):
        return self.functions[name].invoke(event, {"publish": self.publish})

    def publish(self, event_name, event):
        """Run every function that listens to this event, without waiting."""
        for name in self.triggers.get(event_name, []):
            self.background.submit(self.invoke, name, event)

    def report(self):
        return {name: f.report() for name, f in self.functions.items()}
