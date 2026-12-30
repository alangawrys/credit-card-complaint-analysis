import argparse
import json
import time
from pathlib import Path
from typing import Literal
import ollama
import pandas as pd
from pydantic import BaseModel
from categories import CATEGORIES, CATEGORY_DESCRIPTIONS

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_FILE = REPO_ROOT / "data" / "processed" / "llm_sample.parquet"
CACHE_DIR = REPO_ROOT / "data" / "processed" / "llm_cache"

MAX_CHARS = 3000   # longer narratives are cut to keep each prompt small


class Classification(BaseModel):
    category: Literal[tuple(CATEGORIES)]


CATEGORY_LIST = "\n".join(f"- {name}: {desc}" for name, desc in CATEGORY_DESCRIPTIONS.items())

SYSTEM_PROMPT = f"""You classify US credit card complaints written by consumers.
Read the complaint and choose the one category that best describes the main problem.

Categories:
{CATEGORY_LIST}

Answer only with JSON in the form {{"category": "<category name>"}}."""


def classify(model, narrative):
    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": narrative[:MAX_CHARS]},
        ],
        format=Classification.model_json_schema(),
        think=False,
        options={"temperature": 0, "num_ctx": 2048},
    )
    return Classification.model_validate_json(response.message.content).category


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    sample = pd.read_parquet(SAMPLE_FILE)
    if args.limit:
        sample = sample.head(args.limit)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"{args.model.replace(':', '_')}.jsonl"

    done = set()
    if cache_file.exists():
        with open(cache_file, encoding="utf-8") as f:
            done = {json.loads(line)["complaint_id"] for line in f}

    todo = sample[~sample["complaint_id"].isin(list(done))]
    print(f"{len(sample) - len(todo)} already cached, {len(todo)} to classify with {args.model}")

    with open(cache_file, "a", encoding="utf-8") as f:
        for i, row in enumerate(todo.itertuples(), start=1):
            start = time.perf_counter()
            try:
                category, error = classify(args.model, row.narrative), None
            except Exception as e:
                category, error = None, str(e)
            seconds = time.perf_counter() - start

            f.write(json.dumps({
                "complaint_id": int(row.complaint_id),
                "model": args.model,
                "category": category,
                "error": error,
                "seconds": round(seconds, 2),
            }) + "\n")
            f.flush()
            print(f"{i:>5}/{len(todo)}  {seconds:5.1f}s  {category or 'ERROR'}")


if __name__ == "__main__":
    main()