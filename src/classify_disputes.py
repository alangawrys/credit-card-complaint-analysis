import argparse
import json
import time
from pathlib import Path
from typing import Literal
import ollama
import pandas as pd
from pydantic import BaseModel
from dispute_types import PURCHASE_PROBLEMS, HANDLING_PROBLEMS

REPO_ROOT = Path(__file__).resolve().parent.parent
IN_FILE = REPO_ROOT / "data" / "processed" / "credit_card_complaints.parquet"
SAMPLE_FILE = REPO_ROOT / "data" / "processed" / "dispute_sample.parquet"
CACHE_DIR = REPO_ROOT / "data" / "processed" / "llm_cache"

SUB_ISSUE = "Credit card company isn't resolving a dispute about a purchase on your statement"
PERIODS = {
    "Sep 2024 to Aug 2025": ("2024-09-01", "2025-09-01"),
    "Sep 2025 to Aug 2026": ("2025-09-01", "2026-09-01"),
}
PER_PERIOD = 400
SEED = 42
MAX_CHARS = 3000


class DisputeLabels(BaseModel):
    purchase_problem: Literal[tuple(PURCHASE_PROBLEMS)]
    handling_problem: Literal[tuple(HANDLING_PROBLEMS)]


def describe(categories):
    return "\n".join(f"- {name}: {desc}" for name, desc in categories.items())


SYSTEM_PROMPT = f"""You read US credit card complaints where the consumer says the card company did not resolve a dispute about a purchase.
Give two labels.

purchase_problem, what went wrong with the purchase itself:
{describe(PURCHASE_PROBLEMS)}

handling_problem, what went wrong with how the card company handled the dispute:
{describe(HANDLING_PROBLEMS)}

Choose the single best label for each. Answer only with JSON in the form
{{"purchase_problem": "<label>", "handling_problem": "<label>"}}."""


def build_sample():
    df = pd.read_parquet(IN_FILE)
    pool = df[~df["is_credit_bureau"] & df["has_narrative"] & ~df["is_repeat_text"] & (df["sub_issue"] == SUB_ISSUE)]

    # leave out the 25 narratives that were read to design the categories
    design_ids = set(pool.sample(n=25, random_state=7)["complaint_id"])
    pool = pool[~pool["complaint_id"].isin(design_ids)]

    parts = []
    for label, (start, end) in PERIODS.items():
        in_period = pool[(pool["date_received"] >= start) & (pool["date_received"] < end)]
        part = in_period.sample(n=PER_PERIOD, random_state=SEED).copy()
        part["period"] = label
        parts.append(part)

    sample = pd.concat(parts, ignore_index=True)
    return sample[["complaint_id", "period", "date_received", "company", "narrative"]]


def classify(model, narrative):
    response = ollama.chat(model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": narrative[:MAX_CHARS]},
        ],
        format=DisputeLabels.model_json_schema(),
        think=False,
        options={"temperature": 0, "num_ctx": 2048},
    )
    return DisputeLabels.model_validate_json(response.message.content)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3.5:4b")
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    if SAMPLE_FILE.exists():
        sample = pd.read_parquet(SAMPLE_FILE)
    else:
        sample = build_sample()
        sample.to_parquet(SAMPLE_FILE, index=False)
        print(f"saved a new sample of {len(sample)} disputes")

    if args.limit:
        sample = sample.head(args.limit)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"disputes_{args.model.replace(':', '_')}.jsonl"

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
                labels, error = classify(args.model, row.narrative), None
            except Exception as e:
                labels, error = None, str(e)
            seconds = time.perf_counter() - start

            f.write(json.dumps({
                "complaint_id": int(row.complaint_id),
                "model": args.model,
                "purchase_problem": labels.purchase_problem if labels else None,
                "handling_problem": labels.handling_problem if labels else None,
                "error": error,
                "seconds": round(seconds, 2),
            }) + "\n")
            f.flush()

            if labels:
                print(f"{i:>4}/{len(todo)}  {seconds:5.1f}s  {labels.purchase_problem}  |  {labels.handling_problem}")
            else:
                print(f"{i:>4}/{len(todo)}  {seconds:5.1f}s  ERROR")


if __name__ == "__main__":
    main()