# Take-home submission — approach

## What ships

| Artifact | Role |
|----------|------|
| [`analyze_calls.py`](analyze_calls.py) | JSON → long CSV → `THEME_RULES` themes → quality flags → trust heuristic → TF-IDF audit → summaries + figures |
| [`requirements.txt`](requirements.txt) | `pandas`, `matplotlib`, `scikit-learn`, `numpy` |
| [`outputs/`](outputs/) | CSVs, PNGs, `theme_tfidf_top_terms.csv`, `trust_score_summary.csv`, `use_cases_long.csv` with `trust_score` |
| [`ANALYSIS_MEMO.md`](ANALYSIS_MEMO.md) | Business memo |
| [`takehome_analysis.ipynb`](takehome_analysis.ipynb) | Runnable notebook + short notes |

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python analyze_calls.py
# Optional: print call_ids with cross-bucket duplicate quotes (for manual JSON audit)
python analyze_calls.py --list-dup-calls
python analyze_calls.py --list-dup-calls 15
```

Matplotlib uses repo-local `.mplconfig/` (see top of `analyze_calls.py`).

---

## Methodology (short)

- **Themes:** Ordered table `THEME_RULES` in `analyze_calls.py` (first keyword match wins; two rules require all keywords). Labels are nearly unique; this is a rapid triage taxonomy, not discovered clusters.
- **TF-IDF audit:** Nonsafety rows only, `label + description` (no quotes). Output: `outputs/theme_tfidf_top_terms.csv`. Does not drive assignment.
- **Cross-bucket duplicates:** Per `call_id`, split `all_quotes_norm` on ` || `; flag if any normalized quote appears on ≥1 safety row and ≥1 nonsafety row. Rates in `outputs/call_level_dup_rates.csv`.
- **Internal speakers:** `speaker_is_voxel()` if `speaker` contains `voxelai.com` or `@voxelai` (lowercased).
- **Trust score:** Deliberately crude triage score in \[0, 1\], not a statistical model (see below). Theme counts and memo priorities are not recomputed on a filtered subset.

**Limitations (bullets):**

- No transcripts—only extraction JSON—so findings are conditional on the extract.
- Keyword themes miss tail language; TF-IDF audit is a coarse coherence check, not validation.
- `voxel_evidence_share` is `None` when there are zero evidence entries; the trust heuristic then scores buyer voice at zero for that row.
- Personal “ambiguous problem” narrative for the role belongs in the **application email**, not a long essay here (README submit list stays lean).

**Bias I am trying not to ignore:** Any ranking of “what customers want” from this table is **confounded** by who spoke (internal vs buyer) and by quotes that appear in more than one bucket. I state priorities in the memo as **inference from messy observational text**, not as a randomized experiment.

**What bugs me about this data (honest reservation):** The **short-quote** flag (`flag_single_short_quote`: substantive non-empty quotes joined under 35 characters) fires on **under 0.2%** of rows in this run (`outputs/quality_flag_rates.csv`). The 35-character cutoff is arbitrary; it barely affects the memo because the flagged slice is tiny. If that rate were high, I would treat many labels as **under-evidenced** and avoid tight theme rankings. Here the bigger concern is still **Voxel-only evidence** and **cross-bucket quote reuse**, not ultra-short quotes.

---

## Trust score (heuristic only)

`trust_score` is a hand-set rubric for sorting examples and sanity checks, not calibrated probability.

- **Corroboration (max 0.35):** 0 if `evidence_count < 1`; else `min(0.35, 0.175 × min(evidence_count, 2))` so a second evidence line helps, then saturates.
- **Buyer voice (max 0.45):** `(1 − voxel_evidence_share) × 0.45` when share is defined; if share is missing (`None`), this term is 0.
- **Quote clarity (+0.2):** Added when the row is not flagged hedged (regex on `evidence_text` for a small set of hedging phrases).

Sum is capped at 1.0. Written to `outputs/use_cases_long.csv`; `outputs/trust_score_summary.csv` has mean and quantiles by bucket.

---

## Trade-offs and what I ignored

- **Why I did not reach for clustering or a few-shot LLM first:** It is tempting to throw an embedding clusterer or a few-shot judge at this, but with **roughly half** of calls showing cross-bucket quote contamination and a **large** voxel-only evidence share, an unsupervised model risks **latching onto internal sales and CS language** and returning **confident-looking** groups that mostly reflect **our** pitch, not stable buyer demand. Explicit rules are a **humbling** baseline: they are wrong in obvious places, but you can **read** the failure modes in a PR and pair them with the TF-IDF audit CSV. A learned model would need **labeled** examples and an eval harness before I would trust its rankings for roadmap work—time I did not have inside the take-home window.
- **Time box:** This was a **2–3 hour** pass. Rules are easy to audit in review; a classifier would need labels and metrics I did not build here.
- **Anomalies I deprioritized:** Single-call themes, one-off privacy or regulatory hits, and odd retail/dock keyword collisions. I parked retail-adjacent language in a peripheral bucket so the memo could stay focused on patterns that repeat **across many calls** in this slice.
- **Trust score weights:** The coefficients are a **deliberate stub** for sorting examples, not fit to data. The memo leans on **flags and call-level dup stats** for the main cautionary story, not on fine differences in `trust_score`.
- **If this were ~10 weeks:** Curate a few hundred labeled rows with PM alignment; train or prompt a small model (or few-shot LLM judge) to assign themes; report precision/recall or macro-F1 against that gold set; iterate rules or fine-tune from error analysis. Same gold set could score bucket exclusivity and quote reuse against transcript snippets.

---

## If this were a 10-week internship

- Gold-set labeling and measured theme quality (F1 or equivalent).
- Explicit vendor-vs-customer channels in the extract, not only post-hoc share.
- Extractor changes: speaker-filtered demand pass, quote-level dedupe, mutually exclusive safety/nonsafety constraints.
- Optional: embeddings + semi-supervised naming, calibrated on the gold set.
