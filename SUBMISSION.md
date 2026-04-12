# Take-home submission — approach

## What ships

| Artifact | Role |
|----------|------|
| [`analyze_calls.py`](analyze_calls.py) | Ingest JSON → long CSV → theme heuristics → quality flags → TF-IDF theme audit → summary tables + charts |
| [`requirements.txt`](requirements.txt) | `pandas`, `matplotlib`, `scikit-learn`, `numpy` |
| [`outputs/`](outputs/) | CSVs, PNGs, and `theme_tfidf_top_terms.csv` (per-theme TF-IDF on label+description) |
| [`ANALYSIS_MEMO.md`](ANALYSIS_MEMO.md) | Business memo |
| [`takehome_analysis.ipynb`](takehome_analysis.ipynb) | Runnable notebook + short notes |

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python analyze_calls.py
```

Matplotlib config uses repo-local `.mplconfig/` (see top of `analyze_calls.py`).

---

## Methodology and limitations

**Themes.** Nonsafety labels are almost unique strings, so themes are **ordered keyword rules** over `label + description + evidence`. Rules are intentionally boring to read in code—they trade elegance for inspectability in a 2–3 hour window.

**TF-IDF audit.** Separately, for nonsafety rows only, I vectorize **`label + description` (quotes excluded)** with `TfidfVectorizer` and write **mean TF-IDF per theme** top terms to `outputs/theme_tfidf_top_terms.csv`. That file does not drive assignment; it **audits** whether rule buckets have coherent language. A 10-week internship version would iterate rules against that table or move to **embedding + semi-supervised** labeling with a small gold set.

**Peripheral / non-core bucket.** I removed **brand-name** keywords from rules. A few rows that mix retail language with dock terms may bucket with **dock** on keyword overlap; the memo states that tradeoff explicitly.

**Internal vs customer speakers.** `speaker_is_voxel()` is true when the evidence `speaker` string contains **`voxelai.com`** or **`@voxelai`** (lowercased). In this dataset, internal lines look like `Name <fake.name@voxelai.com>`. I spot-checked multiple JSON files; if a future dataset used a different alias, this heuristic would need updating.

**Cross-bucket duplicate quotes.** For each `call_id`, I split each row’s normalized quotes from `all_quotes_norm` on ` || ` and flag the call if **any** quote string appears on at least one safety row and at least one nonsafety row. I manually compared this to source JSON for high-profile examples (e.g. cross-site dashboard duplicated across buckets); the pattern matches README’s dock-plate-style duplication, not a separator bug in the script.

**What I did not have.** Full transcripts—only the extraction JSON—so I cannot re-judge model hallucinations against audio; findings are **conditional on the extract**.

**Personal “messy problem” narrative** for the job application stays in the **application email** per the job post, not duplicated here.

---

## If this were a 10-week internship

- Build a **small gold set** (e.g. 30 calls) with PM-aligned taxonomy and measure rule / model precision on nonsafety themes.  
- Add **explicit customer vs vendor** attribution columns, not only “Voxel-only evidence.”  
- For the extractor: **prompt-level mutual exclusivity** between safety and nonsafety, plus **quote-level dedupe** before publishing JSON (see memo).  
- Optional: **embedding clustering** on use-case text + human cluster naming, calibrated against the gold set.
