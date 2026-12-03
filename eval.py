import hashlib
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from main import classify, load_prompt

CACHE = Path("results_cache.json")


def run_eval(prompt_version):
    with open("golden.jsonl", encoding="utf-8") as f:
        cases = [json.loads(line) for line in f if line.strip()]

    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}

    correct = 0
    failures = []

    for number, case in enumerate(cases, start=1):
        prompt = load_prompt("classifier", prompt_version, ticket=case["ticket"])
        key = hashlib.sha256(f"{os.getenv('MODEL')}\n{prompt}".encode()).hexdigest()

        # Call the model only if this answer is not saved yet
        if key not in cache:
            cache[key] = classify(case["ticket"], prompt_version)  # temperature=0
            CACHE.write_text(json.dumps(cache))
            time.sleep(4)

        result = cache[key]
        print(f"{prompt_version} #{number}: {result}")

        if result.lower() == case["expected"].lower():
            correct += 1
        else:
            failures.append((number, case["ticket"], case["expected"], result))

    percent = correct * 100 / len(cases)
    print(f"Prompt {prompt_version}: {correct}/{len(cases)} correct ({percent:.0f}%)")
    return failures


if __name__ == "__main__":
    load_dotenv()
    results = {version: run_eval(version) for version in ("v1", "v2")}

    for version, failures in results.items():
        print(f"\nFailing cases for {version}:")
        if not failures:
            print("None")
        for number, ticket, expected, got in failures:
            print(f"#{number} {ticket} | expected: {expected} | got: {got!r}")