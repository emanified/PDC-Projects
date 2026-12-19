"""
Chapter 6 Project, part 3: a chain of remote objects with Pyro4
---------------------------------------------------------------
Each stage is a separate server. It does its part of the work, then calls the
next stage as if it were a local object. Answers travel back along the chain.

    client -> stage 1 (split) -> stage 2 (count) -> stage 3 (rank)

Run the name server first, then each stage in its own terminal:
    pyro4-ns
    python stage_server.py 3
    python stage_server.py 2
    python stage_server.py 1
"""
import re
import sys
from collections import Counter

import Pyro4

STOP_WORDS = {"a", "is", "the", "to", "of", "and", "it", "that", "as", "has",
              "so", "with", "over", "than", "can", "when", "we", "if", "there"}


def split_words(text):
    return re.findall(r"[a-z]+", text.lower())


def count_words(words):
    return dict(Counter(w for w in words if w not in STOP_WORDS))


def rank_words(counts):
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:5]


STAGES = {1: split_words, 2: count_words, 3: rank_words}


class Stage:
    def __init__(self, number):
        self.number = number
        self.work = STAGES[number]

    @Pyro4.expose                         # only this method is remote
    def process(self, data):
        print(f"stage {self.number}: {self.work.__name__}", flush=True)
        output = self.work(data)
        if self.number == len(STAGES):
            return {"result": output, "route": [self.number]}
        with Pyro4.Proxy(f"PYRONAME:document.stage{self.number + 1}") as following:
            answer = following.process(output)
        answer["route"].append(self.number)
        return answer


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2", "3"):
        sys.exit("Usage: python stage_server.py 1|2|3")
    number = int(sys.argv[1])
    with Pyro4.Daemon(host="127.0.0.1") as daemon, Pyro4.locateNS() as ns:
        uri = daemon.register(Stage(number))
        ns.register(f"document.stage{number}", uri)
        print(f"stage {number} ready at {uri}", flush=True)
        daemon.requestLoop()


if __name__ == "__main__":
    main()
