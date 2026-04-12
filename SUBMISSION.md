# Submission

## What this is

A take-home analysis of the `safety-nonsafety/` dataset from the Voxel AI Research and Analytics Intern assignment. The goal is to produce a cleaned view of the non-safety opportunity set, identify quality issues in the extraction output, surface the top non-safety opportunities, and recommend a workflow improvement.

## Files included

| File | What it does |
|---|---|
| `analysis.ipynb` | Jupyter notebook that loads all 99 JSON files, flattens the extraction into one row per label, normalizes non-safety labels, and runs the full analysis |
| `memo.md` | Business memo answering the four assignment questions directly |
| `SUBMISSION.md` | This file — explains the approach and what was done |

## Approach

**Unit of analysis:** Each JSON file represents one anonymized customer call. The extraction in each file contains two lists — `safety_use_cases` and `nonsafety_use_cases` — each with a label, description, and evidence snippets.

**Workflow:**

1. Loaded all 99 files using `Path('safety-nonsafety').glob('*.json')`.
2. Flattened every use case into a single row with file, meeting title, bucket (safety/nonsafety), label, description, evidence count, quotes, speakers, timestamps, and first quote.
3. Computed basic dataset stats: total files, total rows, safety vs. non-safety split, unique label counts, evidence distribution.
4. Normalized the 231 non-safety labels into ~12 practical categories using a keyword-based function. The categories cover operational monitoring, reporting/exports, workflow management, platform tools, labor savings, business value/ROI, security, compliance, quality, engagement, commercial items, and a small "other" bucket.
5. Identified quality issues: cross-bucket duplicates (same label in both safety and non-safety within one file), low-evidence labels (0-1 supporting quotes), safety-adjacent labels misclassified into the non-safety bucket, and generic admin items that are not product use cases.
6. Built a compact review table and before/after normalization examples.
7. Wrote up findings in the memo.

## Why the normalization is lightweight

I used simple keyword matching rather than trying to build a perfect taxonomy. There are a few reasons for this:

- With 228 unique labels out of 231 rows, any normalization scheme will be imperfect. The goal was to get labels into usable groups, not to create a final production taxonomy.
- A more sophisticated approach (embedding similarity, clustering, LLM-based classification) would be harder to audit and explain. For a take-home, I wanted the logic to be readable and the choices to be visible.
- The keyword rules can be inspected and adjusted. If a label lands in the wrong bucket, you can see exactly why and fix the rule.
- The "other" bucket is intentionally small (~3 labels after tuning). I expanded the rules until the remaining uncategorized items were genuinely hard to place.

## What was optimized for

- **Honesty over polish.** The memo says where confidence is low and where categories are approximate. It does not overclaim.
- **Grounding in the data.** Every claim in the memo can be traced back to specific counts or examples in the notebook.
- **Readability.** The notebook is structured so each section does one thing and the output is human-readable without needing pandas or matplotlib.
- **Completeness.** The notebook processes all 99 files. The stats cover the full dataset, not a sample.

## Main conclusions

1. The extraction output is useful as a first pass but not reliable enough to use directly. Labels are almost all unique, the safety/non-safety boundary leaks, and 15% of non-safety labels have minimal evidence.
2. After normalization, the three strongest non-safety opportunity signals are: operational monitoring (dock doors, trailers, after-hours, congestion), reporting and exports (dashboards, BI integration, executive summaries), and workflow and action management (corrective actions, coaching, accountability).
3. These three themes account for roughly 65% of all non-safety labels and appear across many different customer calls.
4. The most impactful extraction workflow improvement would be adding a constrained label set so the pipeline outputs a structured category alongside the free-text description.
