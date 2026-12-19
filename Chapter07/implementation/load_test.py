"""
Chapter 7 Project: a day of customers
-------------------------------------
Sends a quiet morning, a lunch rush and a quiet night to the running app,
shows how it scales, and compares the cost with a server that is always on.

Run:  python load_test.py            (while the app is running)
"""
import json
import statistics
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:8000"
SERVER_PRICE_PER_HOUR = 0.02              # example price of a small server


def call(path, data=None):
    body = json.dumps(data).encode() if data else None
    with urllib.request.urlopen(URL + path, body, timeout=30) as reply:
        return json.load(reply)


def order(n):
    start = time.perf_counter()
    result = call("/orders", {"customer": f"Customer-{n}",
                              "items": ["Pizza", "Juice"]})
    return time.perf_counter() - start, result


def phase(title, customers, at_once):
    with ThreadPoolExecutor(at_once) as pool:
        answers = list(pool.map(order, range(customers)))
    times = [t for t, _ in answers]
    print(f"{title:<14} {customers:>3} orders, {at_once:>2} at once:  "
          f"typical {statistics.median(times):.2f}s  slowest {max(times):.2f}s  "
          f"instances {call('/metrics')['place_order']['instances_now']}")
    return [o["id"] for _, o in answers]


def main():
    before = call("/metrics")
    ids = phase("Quiet morning", 5, 1) + phase("Lunch rush", 100, 20)
    print("Night: nobody orders for 4 seconds ...")
    time.sleep(4)
    after = call("/metrics")

    print("\n----- Report -----")
    for name, f in after.items():
        print(f"{name:<18} calls {f['calls'] - before[name]['calls']:>3}  "
              f"most instances {f['most_instances']:>2}  instances now "
              f"{f['instances_now']}")
    cost = sum(f["cost"] - before[n]["cost"] for n, f in after.items())
    per_order = cost / len(ids)
    print(f"Serverless cost     : ${cost:.7f} for {len(ids)} orders")
    print(f"Always-on server    : ${SERVER_PRICE_PER_HOUR * 24:.2f} a day, "
          f"busy or not")
    print(f"Serverless is cheaper below about "
          f"{SERVER_PRICE_PER_HOUR * 24 / per_order:,.0f} orders a day "
          f"(example prices)")

    states = {call(f"/orders/{i}")["status"] for i in ids}
    assert len(set(ids)) == 105 and states == {"sent to restaurant"}, states
    assert after["place_order"]["instances_now"] == 0, "did not scale to zero"
    print("Check               : every order was saved and sent to the restaurant")


if __name__ == "__main__":
    main()
