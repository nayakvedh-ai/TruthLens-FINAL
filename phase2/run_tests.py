"""Run the reproducible local evaluation: python run_tests.py"""
import csv
import statistics
import time
from pathlib import Path

from main import reason


def main():
    rows = list(csv.DictReader(Path("test_set.csv").open(encoding="utf-8", newline="")))
    failures = []
    timings = []

    for number, row in enumerate(rows, start=1):
        query = row["query"]
        expected_result = row["expected_result"]
        expected_text = row["expected_text"].casefold()

        reply, proof, forward, backward = reason(query)
        correct = proof["result"] == expected_result and expected_text in reply.casefold()
        status = "PASS" if correct else "FAIL"
        print(f"{status} {number:02d} | {query}\n  {reply}\n  Proof: {proof['result']}; forward steps: {len(forward['steps'])}; backward steps: {len(backward['steps'])}")
        if not correct:
            failures.append(query)

        # Measure the deterministic local reasoner (KB read + matching), excluding
        # HTTP, browser, and dependency-install time. Repeat to reduce timer noise.
        samples = []
        for _ in range(5):
            reason(query)  # warm-up
        for _ in range(101):
            started = time.perf_counter_ns()
            reason(query)
            samples.append((time.perf_counter_ns() - started) / 1_000_000)
        timings.append(statistics.median(samples))

    if timings:
        print(f"Median local reasoner latency across {len(rows)} queries: {statistics.median(timings):.4f} ms")
        print("Timing scope: reason() only; excludes HTTP transport, UI, startup, and package installation.")
    print(f"Result: {len(rows) - len(failures)}/{len(rows)} expected answerability checks passed.")
    if failures:
        raise SystemExit("Failed queries: " + "; ".join(failures))


if __name__ == "__main__":
    main()
