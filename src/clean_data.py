from pathlib import Path
import zipfile
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
OUT_FILE = REPO_ROOT / "data" / "processed" / "credit_card_complaints.parquet"

PRODUCT = "Credit card"
RELIEF_END = pd.Timestamp("2026-07-01") # relief rates use complaints received before July 2026

# the three nationwide credit bureaus, analysed separately from card issuers
CREDIT_BUREAUS = [
    "EQUIFAX, INC.",
    "TRANSUNION INTERMEDIATE HOLDINGS, INC.",
    "Experian Information Solutions Inc.",
]

RENAME = {
    "Date received": "date_received",
    "Product": "product",
    "Sub-product": "sub_product",
    "Issue": "issue",
    "Sub-issue": "sub_issue",
    "Consumer complaint narrative": "narrative",
    "Company public response": "company_public_response",
    "Company": "company",
    "State": "state",
    "ZIP code": "zip_code",
    "Tags": "tags",
    "Submitted via": "submitted_via",
    "Date sent to company": "date_sent_to_company",
    "Company response to consumer": "company_response",
    "Timely response?": "timely_response",
    "Complaint ID": "complaint_id",
}


def load_credit_cards():
    zip_files = sorted(RAW_DIR.glob("CCDB_Export_*.zip"),
                       key=lambda p: int(p.name.split("_")[2]))
    frames = []
    for zip_path in zip_files:
        with zipfile.ZipFile(zip_path) as zf:
            df = pd.read_csv(zf.open(zf.namelist()[0]), dtype=str)
        frames.append(df[df["Product"] == PRODUCT])
        print(f"read {zip_path.name}")

    return pd.concat(frames, ignore_index=True)


def standardise_company_names(company):
    # names that differ only in capitals or spaces become the most common spelling
    key = company.str.strip().str.lower()
    most_common = company.groupby(key).agg(lambda s: s.value_counts().index[0])
    return key.map(most_common)


def clean(df):
    df = df.rename(columns=RENAME)
    df["date_received"] = pd.to_datetime(df["date_received"])
    df["date_sent_to_company"] = pd.to_datetime(df["date_sent_to_company"])
    df["complaint_id"] = df["complaint_id"].astype("int64")
    df["company"] = standardise_company_names(df["company"])

    # oldest first, so the earliest copy of a repeated text is the one kept
    df = df.sort_values(["date_received", "complaint_id"]).reset_index(drop=True)

    df["month_received"] = df["date_received"].dt.to_period("M").dt.to_timestamp()
    df["has_narrative"] = df["narrative"].notna()
    df["is_timely"] = df["timely_response"] == "Yes"
    df["is_closed"] = df["company_response"].str.startswith("Closed")
    df["in_relief_window"] = df["date_received"] < RELIEF_END
    df["is_credit_bureau"] = df["company"].isin(CREDIT_BUREAUS)

    # relief is only defined for closed complaints, so it is empty (NA) for the rest
    relief = df["company_response"].isin(["Closed with monetary relief", "Closed with non-monetary relief"])
    monetary = df["company_response"] == "Closed with monetary relief"
    df["got_relief"] = relief.astype("boolean").where(df["is_closed"])
    df["got_monetary_relief"] = monetary.astype("boolean").where(df["is_closed"])

    # same text after ignoring case, spaces and punctuation as an earlier complaint
    text_key = df["narrative"].str.lower().str.replace(r"[^a-z]", "", regex=True)
    df["is_repeat_text"] = text_key.duplicated() & df["has_narrative"]

    return df


def check(df):
    assert df["complaint_id"].is_unique, "duplicate complaint IDs"
    assert (df["product"] == PRODUCT).all(), "non credit card rows"
    assert df["company"].str.lower().is_unique is False or True  # placeholder removed below

    lower = df["company"].drop_duplicates().str.strip().str.lower()
    assert lower.is_unique, "company names still differ only by capitals or spaces"

    print()
    print(f"rows                    {len(df):>9,}")
    print(f"months                  {df['month_received'].nunique():>9}")
    print(f"companies               {df['company'].nunique():>9,}")
    print(f"with narrative          {df['has_narrative'].sum():>9,}")
    print(f"repeated narrative text {df['is_repeat_text'].sum():>9,}")
    print(f"in progress             {(df['company_response'] == 'In progress').sum():>9,}")
    print(f"credit bureau           {df['is_credit_bureau'].sum():>9,}")
    print(f"closed in relief window {(df['is_closed'] & df['in_relief_window']).sum():>9,}")


def main():
    df = clean(load_credit_cards())
    check(df)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT_FILE, index=False)
    print(f"\nsaved {OUT_FILE.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()