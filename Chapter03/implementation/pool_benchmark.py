"""
Chapter 3 Project, part 2: grading with a process pool
------------------------------------------------------
Shows the four Pool methods, then compares sequential and parallel grading
for growing class sizes.

Run:  python pool_benchmark.py
"""
import multiprocessing as mp
import random
import time

SUBJECTS = 5
CLASS_SIZES = [10, 100, 1000, 10_000, 30_000]


def grade_student(scores):
    """Return (total, average, grade). The loop stands in for slow work,
    such as comparing the paper with others for plagiarism."""
    check = 0
    for i in range(1_000):
        check = (check * 31 + scores[i % SUBJECTS]) % 1_000_003
    total = sum(scores)
    average = total / SUBJECTS
    grade = ("A" if average >= 80 else "B" if average >= 65
             else "C" if average >= 50 else "F")
    return total, average, grade


def make_class(size):
    return [[random.randint(30, 100) for _ in range(SUBJECTS)]
            for _ in range(size)]


def show_pool_methods(pool):
    students = make_class(4)
    one = pool.apply(grade_student, (students[0],))            # waits
    later = pool.apply_async(grade_student, (students[0],))    # does not wait
    all_now = pool.map(grade_student, students)                # waits for all
    in_background = pool.map_async(                            # does not wait
        grade_student, students,
        callback=lambda r: print(f"map_async    callback got {len(r)} results"))
    print(f"apply        {one}")
    print(f"apply_async  {later.get()}")
    print(f"map          grades {[r[2] for r in all_now]}")
    assert in_background.get() == all_now and later.get() == one


def main():
    workers = mp.cpu_count()
    with mp.Pool(workers) as pool:
        show_pool_methods(pool)

        print(f"\nWorkers: {workers}")
        print(f"{'students':>8} {'sequential':>11} {'parallel':>10} {'speedup':>8}")
        for size in CLASS_SIZES:
            students = make_class(size)

            start = time.perf_counter()
            sequential = [grade_student(s) for s in students]
            t_seq = time.perf_counter() - start

            start = time.perf_counter()
            parallel = pool.map(grade_student, students)
            t_par = time.perf_counter() - start

            assert sequential == parallel
            print(f"{size:>8} {t_seq:>10.3f}s {t_par:>9.3f}s {t_seq / t_par:>7.2f}x")


if __name__ == "__main__":
    main()
