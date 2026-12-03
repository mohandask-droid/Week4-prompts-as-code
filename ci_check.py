import sys

from dotenv import load_dotenv
from eval import run_eval

THRESHOLD = 85  # minimum accuracy in percent


def main():
    load_dotenv()
    version = sys.argv[1] if len(sys.argv) > 1 else "v2"

    with open("golden.jsonl", encoding="utf-8") as f:
        total = sum(1 for line in f if line.strip())

    failures = run_eval(version)
    accuracy = (total - len(failures)) * 100 / total

    if accuracy < THRESHOLD:
        print(f"FAIL: {version} accuracy {accuracy:.0f}% is below {THRESHOLD}%")
        sys.exit(1)

    print(f"PASS: {version} accuracy {accuracy:.0f}% meets {THRESHOLD}%")


if __name__ == "__main__":
    main()