"""
Chapter 9 Project: remote debugging
-----------------------------------
The idea behind rpdb: pdb reads and writes a network socket instead of the
keyboard and screen, so a program on another terminal can be debugged.

Terminal 1:  python remote_debug.py program
Terminal 2:  python remote_debug.py connect     then type pdb commands,
             for example: where, p balance_before, next, continue
It listens on this computer only, because pdb can run any command.
"""
import pdb
import socket
import sys
import threading

from bank import Bank

ADDRESS = ("127.0.0.1", 4444)


def remote_breakpoint():
    """Wait for a debugger to connect, then stop in the calling function."""
    with socket.create_server(ADDRESS) as server:
        print("Paused, waiting for a debugger on port", ADDRESS[1], flush=True)
        conn, _ = server.accept()
    stream = conn.makefile("rw", encoding="utf-8")
    pdb.Pdb(stdin=stream, stdout=stream, nosigint=True).set_trace(
        sys._getframe(1))


def program():
    bank = Bank({"Ali": 100})
    balance_before = bank.accounts["Ali"]
    remote_breakpoint()
    bank.deposit("Ali", 25)
    print(f"Program finished: {balance_before} -> {bank.accounts['Ali']}")


def connect():
    with socket.create_connection(ADDRESS) as conn:
        def show():
            try:
                while data := conn.recv(1024):
                    print(data.decode(errors="replace"), end="", flush=True)
            except OSError:
                pass                      # the program ended

        screen = threading.Thread(target=show)
        screen.start()
        try:
            for line in sys.stdin:
                conn.sendall(line.encode())
        except OSError:
            pass
        screen.join()


if __name__ == "__main__":
    modes = {"program": program, "connect": connect}
    chosen = modes.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if chosen:
        chosen()
    else:
        print(__doc__)
