# Data Quality Log

## Source

The data comes from the CFPB Consumer Complaint Database narratives archive in the FOIA Electronic Reading Room. The archive holds 21 numbered ZIP files. This project uses files 5 to 21, which cover September 2023 to August 2026. Earlier files were left out because CFPB changed the complaint form in August 2023, so categories from before and after the change are not directly comparable.

CFPB notes that the database is not a statistical sample of consumer experiences and that complaints are not verified. Complaint counts therefore describe what consumers submitted, not how often problems actually happened.

## Scope

Only complaints with the product Credit card are kept. This leaves 251,490 complaints across 36 months. Of these, 199,873 are against card issuers and 51,617 are against the three nationwide credit bureaus.

## Checks and results

1. Completeness of months. Every month from September 2023 to August 2026 is present, and no complaint falls outside that window.
2. Duplicate complaints. Every Complaint ID is unique, so no complaint appears twice in the archive.
3. Missing values. Issue, Company, Date received, Company response to consumer and Timely response have no missing values. State is missing for 1,001 complaints (0.4%) and ZIP code for 223 (0.1%).
4. Sub issue. The 238 complaints with no sub issue all belong to Problem with fraud alerts or security freezes. This issue appears to have no sub issue options, so the blanks are expected.
5. Tags and company public response. Tags is empty for 85.3% of complaints and company public response for 52.6%. Both are optional, so an empty value most likely means nothing was given rather than unknown. The values in Tags have not been checked yet.
6. Narrative coverage. 109,519 complaints (43.5%) include a narrative. Coverage is between 34% and 58% in every file through June 2026, then 23% in July 2026 and 0% in August 2026.
7. Repeated narrative text. 9,256 narratives (8.5%) repeat the text of an earlier complaint after ignoring case, spaces and punctuation. A small sample showed reworded copies of the same template that this check does not catch, so 8.5% is a minimum. Repeats are concentrated in Problem with a company's investigation into an existing problem (60.8% of its narratives) and Incorrect information on your report (33.8%), compared with under 1% for most other issues.
8. Unresolved complaints. 3,643 complaints are still in progress. 35% of August 2026 complaints and 9% of July 2026 complaints are in progress, compared with 1% or less in every earlier month.
9. Timely response. 99.5% of complaints received a timely response. Of the 1,321 that did not, 295 have the outcome Untimely response and 1,026 were closed late.
10. Privacy redaction. CFPB replaces names, account numbers and dates in narratives with XXXX, and some ZIP codes are shortened to their first three digits.
11. Credit bureaus. Equifax, TransUnion and Experian account for 51,617 credit card complaints (20.5%). Most fall under Problem with a company's investigation into an existing problem (21,410) and Incorrect information on your report (21,335), and almost none involve purchases, fees or payments. Their relief is almost never monetary.

## Decisions

1. Volume and issue trends use all complaints in scope, because they do not need narrative text and every month is complete.
2. Relief rates use September 2023 to June 2026 and include only closed complaints. In progress and Untimely response are left out because they have no final outcome. Complaints that were closed late are kept.
3. Relief is described as relief reported by the company. CFPB does not verify it, so it is not treated as proof that the company was at fault.
4. Timely response is reported only as context, because it has too little variation to rank themes or companies.
5. The LLM sample is drawn only from complaints with a narrative, and only one copy of each normalized text is kept.
6. The main analysis uses card issuers only. A card issuer cannot change how a credit bureau handles disputes, and the bureau complaints follow a different pattern, so they are flagged and reported separately rather than deleted.

## Limitations and open questions

1. July and August 2026 are underrepresented in any result based on narratives.
2. Consumers who chose to share a narrative may differ from those who did not, so LLM results describe narrative complaints only.
3. Reworded templates remain after deduplication and may affect both trends and LLM accuracy.
4. Most complaints under Incorrect information on your report are against the credit bureaus. The 11,016 against card issuers likely concern what the issuer reported to the bureaus, based on a small sample of narratives, but this has not been checked at scale.
5. The missing narratives in the final months are assumed to come from narrative publishing ending on August 14, 2026. This has not been verified.
6. The credit bureaus received 6,667 complaints under Getting a credit card, which this data does not explain.
7. Larger issuers have more customers, and the data has no customer counts, so complaint volume by company is not a measure of service quality.

## Cleaning results

The script src/clean_data.py reads the 17 archive files, keeps only credit card complaints and saves them to data/processed/credit_card_complaints.parquet. Its counts match the inspection notebook exactly, with 251,490 complaints across 36 months, 109,519 narratives, 9,256 repeated narrative texts and 3,643 complaints in progress.

Column names are converted to lowercase with underscores so they can be used in SQL without quoting. No rows are removed. Instead the script adds flag columns so each analysis can select the rows it needs.

1. has_narrative marks complaints that include a narrative.
2. is_closed marks complaints with a closed outcome.
3. in_relief_window marks complaints received before July 2026.
4. got_relief and got_monetary_relief mark relief reported by the company. They are empty for complaints that are not closed, so averages only use closed complaints.
5. is_repeat_text marks narratives whose text matches an earlier complaint. The earliest copy is not marked.
6. is_credit_bureau marks the 51,617 complaints against Equifax, TransUnion and Experian.

235,090 closed complaints fall inside the relief window, of which 184,100 are against card issuers and are used for relief rates.