# Bank with a Bug

Chapter 9 project on debugging and testing. `BuggyBank` loses money when several
threads use it at once:

```text
BuggyBank  expected 200, got 27
Bank       expected 200, got 200
```

`deposit()` reads the balance and writes it back a bit later. If another thread
deposits in between, that money is overwritten. `Bank` fixes it with a lock. It
has to be an `RLock`, because `transfer()` calls `withdraw()` and `deposit()`
while already holding it.

```powershell
python bank.py
python debug_demo.py race
python debug_demo.py postmortem
python -m unittest -v
```

- `debug_demo.py` replays a pdb session. Add `-i` to type the commands yourself.
- `test_bank.py` has nine unittest tests, for both the buggy and fixed version.
- `remote_debug.py` is pdb over a socket, the same idea as rpdb. Run
  `python remote_debug.py program` in one terminal and
  `python remote_debug.py connect` in another.

The book also uses nose, but it doesn't work on current Python versions, so the
tests are found with `python -m unittest` instead. Winpdb is not used.
