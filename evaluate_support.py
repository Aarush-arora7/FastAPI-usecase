import json
from pathlib import Path

from fastapi.testclient import TestClient

from main import app


def main():
    cases_path = Path(__file__).with_name("eval_cases.json")
    cases = json.loads(cases_path.read_text(encoding="utf-8"))

    correct = 0
    classified = 0
    errors = 0

    with TestClient(app, raise_server_exceptions=False) as client:
        for case in cases:
            question = case["question"]
            expected = case["expected_category"]

            response = client.post("/ai-support", json={"question": question})

            if response.status_code != 200:
                errors += 1
                print(f"ERROR | {response.status_code} | {question}")
                print(f"        {response.text}")
                continue

            actual = response.json()["category"]
            classified += 1

            if actual == expected:
                correct += 1
                print(f"PASS  | {actual} | {question}")
            else:
                print(f"MISS  | expected {expected}, got {actual} | {question}")

    print(f"\nClassified {classified}/{len(cases)} questions. Request errors: {errors}")
    if classified:
        print(f"Category accuracy: {correct}/{classified} ({correct / classified:.0%})")
    else:
        print("Category accuracy unavailable because no requests succeeded.")


if __name__ == "__main__":
    main()