"""
Chapter 6 Project, part 2: producer. Splits a document into pieces, sends one
task per piece and merges the answers (the map-reduce idea).

Run:  python count_document.py [file]
"""
import re
import sys
from collections import Counter
from pathlib import Path

from tasks import count_words

DEFAULT = (Path(__file__).parent.parent
           / "socket_files" / "documents" / "distributed.txt")


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    lines = path.read_text(encoding="utf-8").splitlines()

    # delay() only puts a message on the broker, so this loop is instant
    pending = [count_words.delay([line]) for line in lines]
    print(f"Sent {len(pending)} tasks, first one ready? {pending[0].ready()}")

    total, done_by = Counter(), Counter()
    for result in pending:
        worker, counts = result.get(timeout=30)
        total.update(counts)
        done_by[worker.split("@")[0]] += 1

    print("Tasks per worker:", dict(done_by))
    print("Top words       :", total.most_common(5))
    expected = Counter(re.findall(r"[a-z]+", "\n".join(lines).lower()))
    assert total == expected, "a piece was lost!"


if __name__ == "__main__":
    main()
