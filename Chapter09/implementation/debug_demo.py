"""
Chapter 9 Project: finding the bug with pdb
-------------------------------------------
pdb normally waits for you to type. Here the commands come from a list, so
each session can be replayed and read. Add -i to type them yourself.

Run:  python debug_demo.py race           stop inside deposit() and look
      python debug_demo.py postmortem     inspect a crash after it happened
      python debug_demo.py race -i        interactive
"""
import io
import pdb
import sys

from bank import BuggyBank


def make_debugger(commands):
    if "-i" in sys.argv:
        print("Try:", ", ".join(commands))
        return pdb.Pdb()

    class Replay(io.StringIO):
        def readline(self, *args):        # show each command as if typed
            line = super().readline(*args)
            print(line, end="")
            return line

    return pdb.Pdb(stdin=Replay("\n".join(commands) + "\n"), stdout=sys.stdout,
                   nosigint=True, readrc=False)


def race():
    """Stop after the read, let "another thread" deposit, then continue."""
    bank = BuggyBank({"Ali": 100})
    debugger = make_debugger([
        "next",                           # the amount was checked
        "next",                           # balance was read
        "p balance",
        "!self.accounts[name] += 50",     # what another thread could do now
        "p self.accounts",
        "return",                         # finish deposit()
        "p self.accounts",                # the other 50 is gone!
        "continue",
    ])
    debugger.runcall(bank.deposit, "Ali", 10)
    print(f"\nFinal balance {bank.accounts['Ali']}, should be 160. The other "
          "deposit was overwritten: read and write must be one locked step.")


def postmortem():
    bank = BuggyBank({"Ali": 100})
    try:
        bank.transfer("Ali", "Sara", 10)
    except KeyError as error:
        print(f"Crashed with KeyError: {error}. Looking back at the crash:")
        debugger = make_debugger(["where", "args", "p self.accounts", "quit"])
        debugger.reset()
        debugger.interaction(None, error.__traceback__)


if __name__ == "__main__":
    demos = {"race": race, "postmortem": postmortem}
    chosen = demos.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if chosen:
        chosen()
    else:
        print(__doc__)
