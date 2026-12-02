import os
import re
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

PROMPT_DIR = Path(__file__).parent / "prompts"


def load_prompt(name, version, **variables):
    """Read prompts/<name>_<version>.txt and fill its {variables}."""
    path = PROMPT_DIR / f"{name}_{version}.txt"
    text = path.read_text(encoding="utf-8")

    missing = set(re.findall(r"\{(\w+)\}", text)) - set(variables)
    if missing:
        raise ValueError(f"Missing variables: {missing}")

    return re.sub(r"\{(\w+)\}", lambda m: str(variables[m.group(1)]), text)


def classify(ticket, version):
    prompt = load_prompt("classifier", version, ticket=ticket)
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return (response.choices[0].message.content or "").strip()


if __name__ == "__main__":
    load_dotenv()
    version = input("Prompt version (v1/v2): ").strip()
    ticket = input("Ticket: ").strip()
    print("Result:", classify(ticket, version))