# Take-home submission — approach

## Scope assumptions (no Voxel email per README)

- **Adjacent opportunities:** Primary signal = **`nonsafety_use_cases`**, with explicit acknowledgment that **dock / door / PIT** topics blur across buckets. I separated **recurring product-adjacent themes** from one-off admin items when choosing the Top 3.
- **Top 3 ranking:** **Distinct calls touched** (among calls with ≥1 extracted row) first, then a **spot check that customer-attributed evidence exists** so themes are not only frequent but partly buyer-voiced.
- **Personal “messy problem” story** for the job application stays in the application email, not duplicated here.

## What ships in this repo

| Artifact | Role |
|----------|------|
| [`analyze_calls.py`](analyze_calls.py) | Single script: ingest → long CSV → themes → quality flags → summary tables + charts |
| [`requirements.txt`](requirements.txt) | `pandas`, `matplotlib` |
| [`outputs/`](outputs/) | `use_cases_long.csv`, coverage + theme + quality summaries, PNG figures |
| [`ANALYSIS_MEMO.md`](ANALYSIS_MEMO.md) | 1–2 page memo answering the two business questions + deliverables |
| [`takehome_analysis.ipynb`](takehome_analysis.ipynb) | Optional entry point that runs the script from a notebook |

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python analyze_calls.py
```

Matplotlib writes config under repo-local `.mplconfig/` (see top of `analyze_calls.py`).

## Method (short)

1. **Flatten** each JSON to one row per extracted use case with joined evidence and a simple **Voxel vs non-Voxel speaker** heuristic on evidence lines.
2. **Coverage:** 99 files on disk; 7 have **zero** safety + nonsafety rows (`outputs/all_calls_coverage.csv`). Most percentages that say “per call” use the **92** calls that appear in the long table.
3. **Themes:** Because nonsafety labels are ~unique strings, themes are **keyword rules** over `label + description + evidence`, applied in **priority order** (specific phrases before broad tokens). Imperfect but inspectable in code.
4. **Quality:** Automated flags for **cross-bucket duplicate quotes**, **duplicate labels across buckets**, **Voxel-only evidence**, **hedging language**, and very short evidence joins—useful for triage, not as gold labels.

## Tools

In-repo Python only for the quantitative pass. **Narrative in `ANALYSIS_MEMO.md` and this file is written for human review**, not pasted from an LLM.

## If extended

Stratified human audit on ~25 calls; explicit **customer vs vendor** attribution column; calibrated confidence from quote length + multi-evidence depth.
