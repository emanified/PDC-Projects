"""
Chapter 6 Project, part 3: client. It knows only the name of the first stage,
not where any stage runs.

Run:  python client.py [file]
"""
import sys
from pathlib import Path

import Pyro4

DEFAULT = (Path(__file__).parent.parent
           / "socket_files" / "documents" / "distributed.txt")


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    with Pyro4.Proxy("PYRONAME:document.stage1") as first_stage:
        answer = first_stage.process(path.read_text(encoding="utf-8"))
    print("Answer came back through stages:", answer["route"])
    for word, count in answer["result"]:
        print(f"  {word:<12} {count}")
    assert answer["route"] == [3, 2, 1]


if __name__ == "__main__":
    main()
