# Bank with a Hidden Bug

A debugging and testing project for Chapter 9. `BuggyBank` loses money when
several threads use it. The project finds the bug with a debugger, fixes it in
`Bank`, and proves the fix with tests.

## Chapter 9 concepts used

| Concept | Where it appears |
|---|---|
| Stepping with pdb | `debug_demo.py race` stops inside `deposit()` |
| Post-mortem debugging | `debug_demo.py postmortem` inspects a crash afterwards |
| Breakpoint in the code | `remote_breakpoint()` in `remote_debug.py` |
| Remote debugging (rpdb) | pdb connected to a network socket |
| unittest | `setUp`, `assertEqual`, `assertAlmostEqual`, `assertRaises`, `subTest` |
| Automatic test discovery (nose) | `python -m unittest` finds `test_bank.py` itself |

Two tools from the book are replaced. `nose` is no longer maintained and does
not work on current Python versions, so test discovery is done by `unittest`.
`rpdb` is a small wrapper around pdb, so `remote_debug.py` shows the idea
directly. Winpdb Reborn is a graphical debugger and is not used here.

## Run

No extra packages needed.

```powershell
python bank.py
python debug_demo.py race
python debug_demo.py postmortem
python -m unittest -v
```

Add `-i` to a debug demo to type the pdb commands yourself. Remote debugging
needs two terminals:

```powershell
python remote_debug.py program
python remote_debug.py connect
```

## The bug

`deposit()` reads the balance and writes it back a moment later. If another
thread deposits in between, its money is overwritten:

```text
BuggyBank  expected 200, got 27
Bank       expected 200, got 200
```

The fix is a lock around the read and the write. It is an `RLock`, because
`transfer()` holds it while calling `withdraw()` and `deposit()`.

## How it is verified

Nine tests. They include one that shows the buggy version losing money, one
that shows the fixed version is exact, and one that checks that transfers in
opposite directions do not deadlock.
