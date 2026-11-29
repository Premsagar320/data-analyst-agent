import re
import pandas as pd
from agent import app

CSV = "data/titanic.csv"


def get_tests():
    """Compute expected answers dynamically from titanic.csv using pandas."""
    df = pd.read_csv(CSV)
    return [
        ("How many passengers survived?",
         df["Survived"].sum()),
        ("What is the average age of the passengers?",
         df["Age"].mean()),
        ("How many passengers have a missing Age value?",
         df["Age"].isna().sum()),
        ("What percentage of female passengers survived?",
         df[df["Sex"] == "female"]["Survived"].mean() * 100),
        ("What percentage of male passengers survived?",
         df[df["Sex"] == "male"]["Survived"].mean() * 100),
        ("How many passengers are in third class?",
         (df["Pclass"] == 3).sum()),
        ("How many passengers embarked from Southampton (S)?",
         (df["Embarked"] == "S").sum()),
        ("How many passengers have a missing Cabin value?",
         df["Cabin"].isna().sum()),
        ("What is the age of the oldest passenger?",
         df["Age"].max()),
        ("What is the average fare paid by first class passengers?",
         df[df["Pclass"] == 1]["Fare"].mean()),
    ]


def check_answer(text: str, expected, tol: float = 0.005) -> bool:
    """Return True if any number found in *text* is within *tol* of *expected*."""
    expected = float(expected)
    for m in re.finditer(r"[-+]?\d+(?:\.\d+)?", text):
        if abs(float(m.group()) - expected) <= abs(expected) * tol:
            return True
    return False


def run_eval():
    tests = get_tests()
    results = []
    for question, expected in tests:
        r = app.invoke({"csv_path": CSV, "question": question})
        output = r["output"] or r["error"]
        ok = check_answer(output, expected)
        results.append(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] retries={r['retries']} | {question}")
        if not ok:
            print(f"   expected: {expected:.4f}")
            print(f"   got:      {output[:150]}")
    print(f"\nScore: {sum(results)}/{len(results)}")
    return results


if __name__ == "__main__":
    run_eval()
