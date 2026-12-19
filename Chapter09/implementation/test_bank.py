"""
Chapter 9 Project: tests with unittest

Run:  python -m unittest -v              (finds test_*.py by itself)
      python -m unittest test_bank.TestThreads      (one class only)
"""
import threading
import unittest

from bank import Bank, BuggyBank, NotEnoughMoney, busy_day


class TestAccounts(unittest.TestCase):
    def setUp(self):                      # runs before every test
        self.bank = Bank({"Ali": 100, "Sara": 50})

    def test_deposit(self):
        self.bank.deposit("Ali", 25)
        self.assertEqual(self.bank.accounts["Ali"], 125)

    def test_float_amounts(self):
        self.bank.deposit("Ali", 0.1)
        self.bank.deposit("Ali", 0.2)
        self.assertAlmostEqual(self.bank.accounts["Ali"], 100.3)

    def test_transfer_keeps_total(self):
        self.bank.transfer("Ali", "Sara", 30)
        self.assertEqual(self.bank.accounts, {"Ali": 70, "Sara": 80})
        self.assertEqual(self.bank.total(), 150)

    def test_cannot_overdraw(self):
        with self.assertRaises(NotEnoughMoney):
            self.bank.withdraw("Sara", 51)
        self.assertEqual(self.bank.accounts["Sara"], 50)

    def test_bad_amounts(self):
        for amount in (0, -5):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                self.bank.deposit("Ali", amount)

    def test_unknown_target_loses_no_money(self):
        with self.assertRaises(KeyError):
            self.bank.transfer("Ali", "Nobody", 10)
        self.assertEqual(self.bank.total(), 150)


class TestThreads(unittest.TestCase):
    def test_buggy_bank_loses_money(self):
        bank = BuggyBank({"Ali": 0})
        expected = busy_day(bank)
        self.assertLess(bank.accounts["Ali"], expected)

    def test_fixed_bank_is_exact(self):
        bank = Bank({"Ali": 0})
        expected = busy_day(bank)
        self.assertEqual(bank.accounts["Ali"], expected)

    def test_opposite_transfers_do_not_deadlock(self):
        bank = Bank({"Ali": 100, "Sara": 100})

        def swap(source, target):
            for _ in range(20):
                bank.transfer(source, target, 1)

        threads = [threading.Thread(target=swap, args=pair, daemon=True)
                   for pair in (("Ali", "Sara"), ("Sara", "Ali"))]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        self.assertFalse(any(t.is_alive() for t in threads), "deadlock")
        self.assertEqual(bank.accounts, {"Ali": 100, "Sara": 100})


if __name__ == "__main__":
    unittest.main()
