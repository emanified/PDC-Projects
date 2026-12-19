"""
Chapter 9 Project: Bank with a hidden bug
-----------------------------------------
BuggyBank loses money when several threads use it. Bank is the fixed version.
debug_demo.py finds the bug with pdb, test_bank.py proves the fix with tests.

Run:  python bank.py
"""
import threading
import time


class NotEnoughMoney(Exception):
    pass


class BuggyBank:
    def __init__(self, accounts):
        self.accounts = dict(accounts)

    def total(self):
        return sum(self.accounts.values())

    def deposit(self, name, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        balance = self.accounts[name]           # read
        time.sleep(0.0001)                      # another thread can run here
        self.accounts[name] = balance + amount  # write: may undo its work

    def withdraw(self, name, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        balance = self.accounts[name]
        if balance < amount:
            raise NotEnoughMoney(f"{name} has {balance}, needs {amount}")
        time.sleep(0.0001)
        self.accounts[name] = balance - amount

    def transfer(self, source, target, amount):
        if target not in self.accounts:
            raise KeyError(target)
        self.withdraw(source, amount)
        self.deposit(target, amount)


class Bank(BuggyBank):
    """Fixed: one thread at a time. It is an RLock because transfer() holds
    it while calling withdraw() and deposit(), which lock again."""

    def __init__(self, accounts):
        super().__init__(accounts)
        self.lock = threading.RLock()

    def total(self):
        with self.lock:
            return super().total()

    def deposit(self, name, amount):
        with self.lock:
            super().deposit(name, amount)

    def withdraw(self, name, amount):
        with self.lock:
            super().withdraw(name, amount)

    def transfer(self, source, target, amount):
        with self.lock:
            super().transfer(source, target, amount)


def busy_day(bank, threads=8, deposits=25):
    """Every thread deposits 1 into the same account many times."""
    def work():
        for _ in range(deposits):
            bank.deposit("Ali", 1)

    workers = [threading.Thread(target=work) for _ in range(threads)]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    return threads * deposits


def main():
    for bank in (BuggyBank({"Ali": 0}), Bank({"Ali": 0})):
        expected = busy_day(bank)
        print(f"{type(bank).__name__:<10} expected {expected}, "
              f"got {bank.accounts['Ali']}")


if __name__ == "__main__":
    main()
