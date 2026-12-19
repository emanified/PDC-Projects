"""
Chapter 3 Project: Exam Results Centre
--------------------------------------
Scanner processes feed answer sheets to checker processes, which mark them.
The main process then builds the merit list.

  * Spawning / naming   -> every worker is a named Process
  * Process subclass    -> Scanner and Checker extend Process and override run()
  * Background process  -> Monitor is a daemon, it dies with the main process
  * Killing a process   -> a frozen scanner is stopped with terminate()
  * Queue               -> sheets (JoinableQueue) and results (Queue)
  * Pipe                -> main asks the records office for student names
  * Lock                -> screen output
  * RLock               -> Tally: add_result() calls add_marks(), both lock
  * Semaphore           -> checkers share only N_MACHINES marking machines
  * Event               -> the answer key is released
  * Barrier             -> all checkers begin together
  * Condition           -> main sleeps until every sheet is marked

Run:  python exam_center.py
"""
import multiprocessing as mp
import random
import time

N_STUDENTS = 12
N_SCANNERS = 2
N_CHECKERS = 3
N_MACHINES = 2
N_QUESTIONS = 20
PASS_MARK = 10
ANSWER_KEY = [random.Random(1).choice("ABCD") for _ in range(N_QUESTIONS)]


def log(lock, msg):
    with lock:
        print(f"[{time.strftime('%H:%M:%S')}] "
              f"{mp.current_process().name:<14} {msg}", flush=True)


class Tally:
    """Totals in shared memory. add_result() holds the lock and calls
    add_marks(), which locks again, so a plain Lock would deadlock."""

    def __init__(self):
        self.lock = mp.RLock()
        self.marks = mp.Value("i", 0, lock=False)
        self.checked = mp.Value("i", 0, lock=False)

    def add_marks(self, marks):
        with self.lock:
            self.marks.value += marks

    def add_result(self, marks):
        with self.lock:
            self.add_marks(marks)
            self.checked.value += 1


class Scanner(mp.Process):
    """Producer: scans answer sheets and puts them on the queue."""

    def __init__(self, name, rolls, sheets, print_lock):
        super().__init__(name=name)
        self.rolls = rolls
        self.sheets = sheets
        self.print_lock = print_lock

    def run(self):
        for roll in self.rolls:
            time.sleep(random.uniform(0.05, 0.15))
            # each answer is right about 60% of the time
            answers = [right if random.random() < 0.6 else "-"
                       for right in ANSWER_KEY]
            self.sheets.put((roll, answers))
            log(self.print_lock, f"scanned sheet of roll {roll}")


class Checker(mp.Process):
    """Consumer: marks sheets until it receives None."""

    def __init__(self, name, sheets, results, tally, sync):
        super().__init__(name=name)
        self.sheets = sheets
        self.results = results
        self.tally = tally
        self.sync = sync

    def run(self):
        print_lock = self.sync["print_lock"]
        self.sync["all_seated"].wait()              # Barrier
        self.sync["key_released"].wait()            # Event
        log(print_lock, "started marking")
        while True:
            sheet = self.sheets.get()
            if sheet is None:
                self.sheets.task_done()
                break
            roll, answers = sheet
            with self.sync["machines"]:             # Semaphore
                time.sleep(random.uniform(0.1, 0.3))
                marks = sum(a == k for a, k in zip(answers, ANSWER_KEY))
            self.results.put((roll, marks, self.name))
            self.tally.add_result(marks)
            log(print_lock, f"roll {roll} scored {marks}/{N_QUESTIONS}")
            with self.sync["progress"]:             # Condition
                self.sync["progress"].notify_all()
            self.sheets.task_done()
        log(print_lock, "finished")


def monitor(tally, print_lock):
    """Daemon: reports progress forever, until the main process ends."""
    while True:
        time.sleep(0.5)
        log(print_lock, f"progress {tally.checked.value}/{N_STUDENTS}")


def records_office(conn):
    """Other end of the pipe: receives a roll number, sends back a name."""
    names = ["Ali", "Sara", "Omar", "Hina", "Bilal", "Zoya",
             "Hamza", "Maryam", "Usman", "Ayesha", "Danish", "Noor"]
    while True:
        roll = conn.recv()
        if roll is None:
            break
        conn.send(names[(roll - 1) % len(names)])
    conn.close()


def frozen_scanner():
    while True:
        time.sleep(1)


def stop_frozen_scanner(print_lock):
    """Start a process that never ends, notice it and kill it."""
    p = mp.Process(target=frozen_scanner, name="Scanner-Broken")
    p.start()
    p.join(timeout=1)
    log(print_lock, f"{p.name} alive after 1s: {p.is_alive()}, terminating")
    p.terminate()
    p.join()
    log(print_lock, f"{p.name} alive: {p.is_alive()}, exitcode: {p.exitcode}")
    assert not p.is_alive() and p.exitcode != 0


def main():
    sheets = mp.JoinableQueue()
    results = mp.Queue()
    tally = Tally()
    print_lock = mp.Lock()
    sync = {
        "print_lock": print_lock,
        "machines": mp.Semaphore(N_MACHINES),
        "key_released": mp.Event(),
        "all_seated": mp.Barrier(N_CHECKERS),
        "progress": mp.Condition(),
    }

    stop_frozen_scanner(print_lock)

    mp.Process(target=monitor, args=(tally, print_lock),
               name="Monitor", daemon=True).start()

    rolls = list(range(1, N_STUDENTS + 1))
    scanners = [Scanner(f"Scanner-{i + 1}", rolls[i::N_SCANNERS],
                        sheets, print_lock) for i in range(N_SCANNERS)]
    checkers = [Checker(f"Checker-{i + 1}", sheets, results, tally, sync)
                for i in range(N_CHECKERS)]
    for p in scanners + checkers:
        p.start()

    log(print_lock, "releasing the answer key")
    sync["key_released"].set()

    with sync["progress"]:
        sync["progress"].wait_for(lambda: tally.checked.value == N_STUDENTS)

    marked = [results.get() for _ in range(N_STUDENTS)]
    for _ in checkers:
        sheets.put(None)                            # tell checkers to stop
    sheets.join()
    for p in scanners + checkers:
        p.join()

    here, there = mp.Pipe(duplex=True)
    office = mp.Process(target=records_office, args=(there,), name="Records")
    office.start()
    with print_lock:
        print("\n----- Merit list -----")
        for pos, (roll, marks, checker) in enumerate(
                sorted(marked, key=lambda r: (-r[1], r[0])), start=1):
            here.send(roll)
            name = here.recv()
            status = "pass" if marks >= PASS_MARK else "FAIL"
            print(f"{pos:>2}. {name:<8} roll {roll:<3} {marks:>2}/{N_QUESTIONS} "
                  f"{status}  (by {checker})")
        print(f"Class average   : {tally.marks.value / N_STUDENTS:.2f}")
        print(f"Sheets marked   : {tally.checked.value} of {N_STUDENTS}")
    here.send(None)
    office.join()

    assert sorted(r[0] for r in marked) == rolls, "a sheet was lost!"
    assert tally.marks.value == sum(r[1] for r in marked), "marks were lost!"


if __name__ == "__main__":
    main()
