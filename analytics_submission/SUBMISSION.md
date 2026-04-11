# Submission

## What I did

1. Loaded every JSON file into a flat table (one row per extracted use case).
2. Split safety vs. non-safety rows and focused analysis on non-safety.
3. Normalized labels into a small working taxonomy (regex on label + description).
4. Flagged common quality issues: overlap with safety bucket, fragmented / singleton labels, thin evidence, weak lexical match between label and quotes, and Voxel-only vs. customer-attributed evidence.
5. Used the cleaned table plus evidence snippets to recommend three adjacent opportunities and one workflow improvement (see `memo.md`).

## How to run the script

From `analytics_submission/`:

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python analysis.py
```

This writes `cleaned_nonsafety_view.csv` and prints summary statistics.

## Files

- **`memo.md`**  1 page business memo
- **`cleaned_nonsafety_view.csv`**  flattened non-safety rows with normalized themes and quality flags.
- **`analysis.py`**  script that builds the CSV and summaries.
- **`requirements.txt`**  `pandas`, `numpy`.

## Assumptions

- Themes are intentionally coarse; first matching regex wins.
- `support_ratio` is a heuristic (label words present in evidence), not semantic entailment.
- Speaker domain (`voxelai.com`) proxies for “Voxel pitch” vs. customer language.

## Main judgment

I would not trust raw extracted labels as a frequency table because the taxonomy is almost entirely singletons and many rows are demo-led or weakly supported. After normalization and flags, the strongest **adjacent** opportunities to prioritize are: **(1) operational flow / productivity**, **(2) security / LP / access control**, and **(3) workflow and action management**, with evidence called out in the memo.
