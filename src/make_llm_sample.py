from pathlib import Path
import pandas as pd
from categories import cfpb_category

REPO_ROOT = Path(__file__).resolve().parent.parent
IN_FILE = REPO_ROOT / "data" / "processed" / "credit_card_complaints.parquet"
OUT_FILE = REPO_ROOT / "data" / "processed" / "llm_sample.parquet"

SAMPLE_SIZE = 1000
SEED = 42


def main():
    df = pd.read_parquet(IN_FILE)

    # card issuers, with a narrative, first copy of any repeated text only
    pool = df[~df["is_credit_bureau"] & df["has_narrative"] & ~df["is_repeat_text"]]

    sample = pool.sample(n=SAMPLE_SIZE, random_state=SEED).copy()
    sample["cfpb_category"] = [
        cfpb_category(issue, sub_issue)
        for issue, sub_issue in zip(sample["issue"], sample["sub_issue"])
    ]
    sample = sample[["complaint_id", "date_received", "company", "issue",
                     "sub_issue", "narrative", "cfpb_category"]].reset_index(drop=True)

    sample.to_parquet(OUT_FILE, index=False)

    print(f"eligible narratives     {len(pool):>8,}")
    print(f"sample size             {len(sample):>8,}")
    print(f"median narrative length {sample['narrative'].str.len().median():>8,.0f} characters")
    print()
    print(sample["cfpb_category"].value_counts().to_string())
    print(f"\nsaved {OUT_FILE.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()