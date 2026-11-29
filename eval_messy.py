import os
import re
import time
import pandas as pd
from agent import app

CSV = "data/messy.csv"


def get_tests():
    """Compute expected answers dynamically from messy.csv after pandas cleaning."""
    df = pd.read_csv(CSV)
    q = pd.to_numeric(df["quantity"].astype(str).str.strip(), errors="coerce")
    p = pd.to_numeric(
        df["price"].astype(str).str.replace("$", "", regex=False).str.replace(",", "", regex=False).str.strip(),
        errors="coerce",
    )
    cat = df["category"].astype(str).str.strip()
    prod = df["product"].astype(str).str.strip()
    r = pd.to_numeric(df["rating"], errors="coerce")

    return [
        ("What is the total quantity of items ordered across all products?",
         q.sum()),
        ("What is the total revenue across all orders? Revenue is quantity times price.",
         (q * p).sum()),
        ("How many orders have a missing or non-numeric rating?",
         r.isna().sum()),
        ("What is the average price of products in the Electronics category?",
         p[cat == "Electronics"].mean()),
        ("What is the total quantity of Laptop orders?",
         q[prod == "Laptop"].sum()),
    ]


def check_answer(text: str, expected, tol: float = 0.005) -> bool:
    """Return True if any number found in *text* is within *tol* of *expected*."""
    expected = float(expected)
    for m in re.finditer(r"[-+]?\d+(?:\.\d+)?", text):
        if abs(float(m.group()) - expected) <= abs(expected) * tol:
            return True
    return False


def run_suite_in_mode(mode_name: str, use_tools_val: str):
    os.environ["USE_TOOLS"] = use_tools_val
    tests = get_tests()
    results = []
    print(f"\n{'='*70}")
    print(f"RUNNING MESSY DATA EVAL — MODE: {mode_name.upper()} (USE_TOOLS={use_tools_val})")
    print(f"{'='*70}")

    for question, expected in tests:
        t0 = time.perf_counter()
        r = app.invoke({"csv_path": CSV, "question": question})
        elapsed = time.perf_counter() - t0
        output = r["output"] or r["error"]
        ok = check_answer(output, expected)
        results.append({
            "question": question,
            "expected": expected,
            "passed": ok,
            "retries": r["retries"],
            "seconds": elapsed,
            "tool_calls": r.get("tool_calls", 0),
            "output": output,
        })
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] retries={r['retries']} | {elapsed:.2f}s | {question}")
        if not ok:
            print(f"   expected: {expected}")
            print(f"   got:      {output[:150]}")
        # Brief pause to respect API pacing
        time.sleep(1.0)

    passed_count = sum(1 for x in results if x["passed"])
    retries_count = sum(x["retries"] for x in results)
    had_repair = any(x["retries"] > 0 for x in results)
    print(f"\nScore: {passed_count}/{len(results)} | Total Retries: {retries_count} | Repair Loop Triggered: {had_repair}")
    return results


def main():
    # Run in both modes and save output
    lines = []
    results_tools = run_suite_in_mode("Tools Mode (ReAct)", "1")
    results_fixed = run_suite_in_mode("Fixed Pipeline Mode", "0")

    print("\n" + "="*70)
    print("MESSY EVALUATION SUMMARY:")
    print("="*70)
    for mode_name, res in [("Tools Mode", results_tools), ("Fixed Mode", results_fixed)]:
        passed = sum(1 for x in res if x["passed"])
        retries = sum(x["retries"] for x in res)
        repairs = [x for x in res if x["retries"] > 0]
        mean_sec = sum(x["seconds"] for x in res) / len(res)
        print(f"{mode_name}: {passed}/{len(res)} passed, avg {mean_sec:.2f}s, {retries} retries across questions.")
        if repairs:
            print(f"  -> Questions where repair loop fired (retries > 0):")
            for rep in repairs:
                print(f"     - '{rep['question']}' (retries={rep['retries']})")
        else:
            print("  -> No retries needed (clean first attempt).")


if __name__ == "__main__":
    main()
