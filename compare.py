"""
Empirical Comparison: Model-Chosen Tool Loop (ReAct) vs. Fixed Pipeline.

Runs identical questions across three benchmark suites (basic, hard, titanic)
in both modes (USE_TOOLS=1 and USE_TOOLS=0) without mocking or estimation.

Outputs:
  - compare_results.csv  (raw per-run telemetry)
  - compare_results.txt  (console output and summary statistics)
"""

import csv
import io
import os
import statistics
import sys
import time

from agent import app
import eval as eval_basic
import eval_hard
import eval_titanic

CSV_OUTPUT = "compare_results.csv"
TXT_OUTPUT = "compare_results.txt"

FIELDNAMES = [
    "suite",
    "question",
    "mode",
    "passed",
    "retries",
    "seconds",
    "tool_calls",
]


class OutputCapture:
    """Tee stdout to both the console and a string buffer for saving."""
    def __init__(self):
        self.terminal = sys.stdout
        self.buffer = io.StringIO()

    def write(self, message):
        self.terminal.write(message)
        self.buffer.write(message)

    def flush(self):
        self.terminal.flush()
        self.buffer.flush()

    def get_output(self):
        return self.buffer.getvalue()


def load_suites():
    """Load benchmark test cases from their respective modules."""
    return [
        {
            "suite": "basic",
            "csv_path": eval_basic.CSV,
            "tests": eval_basic.TESTS,
            "checker": eval_basic.check_answer,
        },
        {
            "suite": "hard",
            "csv_path": eval_hard.CSV,
            "tests": eval_hard.TESTS,
            "checker": eval_hard.check_answer,
        },
        {
            "suite": "titanic",
            "csv_path": eval_titanic.CSV,
            "tests": eval_titanic.get_tests(),
            "checker": eval_titanic.check_answer,
        },
    ]


def run_comparison():
    capture = OutputCapture()
    sys.stdout = capture

    # Initialize CSV file with header
    with open(CSV_OUTPUT, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()

    suites = load_suites()
    all_records = []
    modes = [("fixed", "0"), ("tools", "1")]

    total_tests = sum(len(s["tests"]) for s in suites) * len(modes)
    print("=" * 80)
    print(f"BENCHMARK COMPARISON: Model-Chosen Tool Loop vs. Fixed Pipeline")
    print(f"Total test cases: {total_tests} across 3 suites (basic, hard, titanic)")
    print("=" * 80)

    test_num = 0
    for s in suites:
        suite_name = s["suite"]
        csv_path = s["csv_path"]
        checker = s["checker"]

        print(f"\n--- Suite: {suite_name.upper()} ({csv_path}) ---")

        for question, expected in s["tests"]:
            for mode_name, use_tools_val in modes:
                test_num += 1
                os.environ["USE_TOOLS"] = use_tools_val

                t0 = time.perf_counter()
                try:
                    r = app.invoke({"csv_path": csv_path, "question": question})
                    elapsed = time.perf_counter() - t0
                    out = r["output"] or r["error"]
                    ok = checker(out, expected)
                    retries = r.get("retries", 0)
                    tool_calls = r.get("tool_calls", 0)
                except Exception as exc:
                    elapsed = time.perf_counter() - t0
                    ok = False
                    retries = -1
                    tool_calls = 0
                    print(f"[{test_num}/{total_tests}] ERROR on '{question}': {exc}")

                record = {
                    "suite": suite_name,
                    "question": question,
                    "mode": mode_name,
                    "passed": int(ok),
                    "retries": retries,
                    "seconds": round(elapsed, 3),
                    "tool_calls": tool_calls,
                }
                all_records.append(record)

                # Persist row immediately
                with open(CSV_OUTPUT, "a", newline="", encoding="utf-8") as fh:
                    writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
                    writer.writerow(record)

                status = "PASS" if ok else "FAIL"
                print(
                    f"[{test_num}/{total_tests}] {mode_name:<5} | {status} | "
                    f"{elapsed:5.2f}s | retries={retries} | tools={tool_calls} | {question[:45]}"
                )

                # Pace calls to respect API rate limits
                time.sleep(1.5)

    # Print summary table
    print("\n" + "=" * 80)
    print("EMPIRICAL COMPARISON SUMMARY TABLE")
    print("=" * 80)

    header = f"{'Mode':<8} | {'Accuracy':<12} | {'Mean (s)':<10} | {'Median (s)':<10} | {'Mean Retries':<13} | {'Mean Tools':<10}"
    print(header)
    print("-" * len(header))

    for mode_name in ["fixed", "tools"]:
        subset = [r for r in all_records if r["mode"] == mode_name]
        if not subset:
            continue
        total = len(subset)
        passed = sum(r["passed"] for r in subset)
        pct = (passed / total) * 100
        acc_str = f"{passed}/{total} ({pct:.1f}%)"

        seconds = [r["seconds"] for r in subset]
        mean_sec = statistics.mean(seconds)
        med_sec = statistics.median(seconds)

        valid_retries = [r["retries"] for r in subset if r["retries"] >= 0]
        mean_retries = statistics.mean(valid_retries) if valid_retries else 0.0

        tool_calls = [r["tool_calls"] for r in subset]
        mean_tools = statistics.mean(tool_calls) if tool_calls else 0.0

        print(
            f"{mode_name:<8} | {acc_str:<12} | {mean_sec:10.2f} | {med_sec:10.2f} | "
            f"{mean_retries:13.2f} | {mean_tools:10.2f}"
        )

    print("=" * 80)
    print(f"Raw data saved to: {CSV_OUTPUT}")
    print(f"Summary log saved to: {TXT_OUTPUT}")

    # Restore stdout and save text output
    sys.stdout = capture.terminal
    full_output = capture.get_output()
    with open(TXT_OUTPUT, "w", encoding="utf-8") as fh:
        fh.write(full_output)


if __name__ == "__main__":
    run_comparison()
