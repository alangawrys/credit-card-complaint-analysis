from pathlib import Path
import pandas as pd
from categories import ISSUE_TO_CATEGORY

REPO_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = REPO_ROOT / "data" / "processed"
CACHE_DIR = PROCESSED / "llm_cache"
OUT_DIR = REPO_ROOT / "outputs" / "powerbi"

FACT_COLUMNS = [
    "complaint_id", "date_received", "company", "issue", "sub_issue", "state",
    "submitted_via", "company_response", "is_timely", "is_closed", "got_relief",
    "got_monetary_relief", "in_relief_window", "has_narrative", "is_repeat_text",
    "is_credit_bureau",
]


def period_label(date):
    if date >= pd.Timestamp("2025-09-01"):
        return "Sep 2025 to Aug 2026"
    
    if date >= pd.Timestamp("2024-09-01"):
        return "Sep 2024 to Aug 2025"
    
    return "Sep 2023 to Aug 2024"


def build_dim_date():
    dates = pd.DataFrame({"date": pd.date_range("2023-09-01", "2026-08-31", freq="D")})
    dates["year"] = dates["date"].dt.year
    dates["quarter"] = dates["date"].dt.year.astype(str) + " Q" + dates["date"].dt.quarter.astype(str)
    dates["month_start"] = dates["date"].dt.to_period("M").dt.to_timestamp()
    dates["month_label"] = dates["date"].dt.strftime("%b %Y")
    dates["period"] = dates["date"].apply(period_label)
    dates["in_relief_window"] = dates["date"] < pd.Timestamp("2026-07-01")
    return dates


def load_cache(name):
    return pd.read_json(CACHE_DIR / name, lines=True)


def main():
    df = pd.read_parquet(PROCESSED / "credit_card_complaints.parquet")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # fact table, one row per complaint
    fact = df[FACT_COLUMNS].copy()
    fact["date_received"] = fact["date_received"].dt.normalize()

    # dimensions
    dim_date = build_dim_date()

    dim_company = df.groupby("company").agg(
        complaints=("complaint_id", "size"),
        is_credit_bureau=("is_credit_bureau", "first"),
    ).reset_index()
    dim_company["company_type"] = dim_company["is_credit_bureau"].map(
        {True: "Credit bureau", False: "Card issuer"})
    dim_company = dim_company.drop(columns="is_credit_bureau")

    dim_issue = pd.DataFrame(list(ISSUE_TO_CATEGORY.items()), columns=["issue", "category"])

    # LLM dispute labels
    dispute_sample = pd.read_parquet(PROCESSED / "dispute_sample.parquet")
    dispute_labels = dispute_sample[["complaint_id", "period", "company"]].merge(
        load_cache("disputes_qwen3.5_4b.jsonl")[["complaint_id", "purchase_problem", "handling_problem"]],
        on="complaint_id")

    # LLM evaluation, both models on the same 1,000 complaints
    llm_sample = pd.read_parquet(PROCESSED / "llm_sample.parquet")
    llm_sample["set"] = ["pilot" if i < 50 else "test" for i in range(len(llm_sample))]
    parts = []
    for model, cache_name in [("qwen3.5:2b", "qwen3.5_2b.jsonl"), ("qwen3.5:4b", "qwen3.5_4b.jsonl")]:
        results = load_cache(cache_name)[["complaint_id", "category"]]
        part = llm_sample[["complaint_id", "cfpb_category", "set"]].merge(results, on="complaint_id")
        part["model"] = model
        parts.append(part)
    llm_evaluation = pd.concat(parts, ignore_index=True).rename(columns={"category": "model_category"})
    llm_evaluation["agree"] = llm_evaluation["model_category"] == llm_evaluation["cfpb_category"]

    tables = {
        "fact_complaints": fact,
        "dim_date": dim_date,
        "dim_company": dim_company,
        "dim_issue": dim_issue,
        "dispute_labels": dispute_labels,
        "llm_evaluation": llm_evaluation,
    }
    
    for name, table in tables.items():
        path = OUT_DIR / f"{name}.parquet"
        table.to_parquet(path, index=False)
        print(f"{name:<16} {len(table):>8,} rows  {path.stat().st_size / 1_000_000:6.1f} MB")


if __name__ == "__main__":
    main()