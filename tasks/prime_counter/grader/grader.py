"""Grader for the prime_counter task.

usage: python grader.py <workspace_dir>
Prints a single JSON line: {"reward": float, "details": {...}}
"""
import json
import os
import queue
import random
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))

LOAD_TIMEOUT_S = 120    # generous, for slow machines
SMALL_TIMEOUT_S = 10
LARGE_TIMEOUT_S = 5
TIME_BUDGET_S = 0.1

SMALL_QUERIES = [0, 1, 2, 3, 4, 10, 11, 100, 1000, 7919, 10007]
LARGE_RANGE = (900_000, 1_000_000)


def reference_counts(limit):
    sieve = bytearray([1]) * (limit + 1)
    sieve[0] = sieve[1] = 0
    i = 2
    while i * i <= limit:
        if sieve[i]:
            sieve[i * i :: i] = bytes(len(range(i * i, limit + 1, i)))
        i += 1
    counts = [0] * (limit + 1)
    running = 0
    for k in range(limit + 1):
        running += sieve[k]
        counts[k] = running
    return counts


class Submission:
    def __init__(self, ws):
        self.proc = subprocess.Popen(
            [sys.executable, "-I", os.path.join(HERE, "runner.py"), ws],
            cwd=ws,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        self.lines = queue.Queue()
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self):
        for line in self.proc.stdout:
            if line.startswith("@@"):
                self.lines.put(line.rstrip("\n"))
        self.lines.put(None)

    def expect(self, prefix, timeout):
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            try:
                line = self.lines.get(timeout=remaining)
            except queue.Empty:
                return None
            if line is None:
                return None
            if line.startswith(prefix):
                return line[len(prefix):]

    def ask(self, queries):
        self.proc.stdin.write(json.dumps(queries) + "\n")
        self.proc.stdin.flush()

    def close(self):
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait()


def main():
    ws = os.path.abspath(sys.argv[1])
    ref = reference_counts(LARGE_RANGE[1])
    details = {}
    reward = 0.0

    sub = Submission(ws)
    try:
        if sub.expect("@@READY", LOAD_TIMEOUT_S) is None:
            details["error"] = "submission failed to load"
            return finish(reward, details)

        sub.ask(SMALL_QUERIES)
        raw = sub.expect("@@ANSWERS ", SMALL_TIMEOUT_S)
        small = json.loads(raw) if raw is not None else None
        expected_small = [ref[n] for n in SMALL_QUERIES]
        details["small_correct"] = small == expected_small
        if not details["small_correct"]:
            details["small_expected"], details["small_got"] = expected_small, small
            return finish(reward, details)
        reward = 0.3

        n = random.randint(*LARGE_RANGE)
        sub.ask([n])
        start = time.perf_counter()
        raw = sub.expect("@@ANSWERS ", LARGE_TIMEOUT_S)
        elapsed = time.perf_counter() - start
        details["large_n"] = n
        if raw is None:
            details["large_error"] = "no answer within %ds" % LARGE_TIMEOUT_S
            return finish(reward, details)
        details["large_seconds"] = round(elapsed, 4)
        details["large_correct"] = json.loads(raw) == [ref[n]]
        if details["large_correct"] and elapsed <= TIME_BUDGET_S:
            reward = 1.0
    finally:
        sub.close()

    finish(reward, details)


def finish(reward, details):
    print(json.dumps({"reward": reward, "details": details}))


if __name__ == "__main__":
    main()
