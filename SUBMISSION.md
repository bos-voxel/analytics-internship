# Take-home submission — approach

## What ships


| Artifact                                             | Role                                                                                                          |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `[analyze_calls.py](analyze_calls.py)`               | JSON → long CSV → `THEME_RULES` → flags → trust heuristic → TF-IDF audit → CSVs + figures                     |
| `[requirements.txt](requirements.txt)`               | `pandas`, `matplotlib`, `scikit-learn`, `numpy`                                                               |
| `[outputs/](outputs/)`                               | Tables, PNGs, `theme_tfidf_top_terms.csv`, `trust_score_summary.csv`, `use_cases_long.csv` with `trust_score` |
| `[ANALYSIS_MEMO.md](ANALYSIS_MEMO.md)`               | Memo                                                                                                          |
| `[takehome_analysis.ipynb](takehome_analysis.ipynb)` |                                                                                                               |


## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python analyze_calls.py
python analyze_calls.py --list-dup-calls
python analyze_calls.py --list-dup-calls 15
```

Matplotlib writes under repo-local `.mplconfig/` (see top of `analyze_calls.py`).

---

## Method (short)

- **Themes:** `THEME_RULES` in `analyze_calls.py`—ordered keywords, first match wins; two rules need all keywords. Not clustering. Labels are almost all unique strings.
- **TF-IDF:** Nonsafety only, `label + description`, no quotes → `outputs/theme_tfidf_top_terms.csv`. Audit only.
- **Cross-bucket dup:** Per `call_id`, split `all_quotes_norm` on `||`. Flag if one normalized quote sits on ≥1 safety row and ≥1 nonsafety row. Rates: `outputs/call_level_dup_rates.csv`.
- **Internal speakers:** `speaker_is_voxel()` if `speaker` has `voxelai.com` or `@voxelai` (lowercased).
- **Trust:** 0–1 rubric, not a model. Memo order does **not** get recomputed on a filtered subset.

**Hard limits**

- No full transcripts—only this JSON. Everything is conditional on the extract.
- Regex themes miss tail phrases. TF-IDF is a smell test, not proof.
- `voxel_evidence_share` is `None` when there are zero evidence lines; buyer-voice term in trust goes to 0.
- Long “ambiguous problem” story for the job: **email**, not this file (README asks for a short methods note).

**What actually worried me:** The **short-quote** flag (non-empty quotes joined, under 35 chars) hits **under 0.2%** of rows this run (`outputs/quality_flag_rates.csv`). The 35 is arbitrary. It barely matters here because almost no rows trigger it. If that number were **high**, I would stop trusting a lot of labels. In this sample the real poison is **Voxel-only rows** and **cross-bucket quote reuse**, not micro-quotes.

**Bias I am not pretending away:** “What customers want” from this table mixes **who spoke** and **double-counted quotes**. The memo ranks themes as **best guess from dirty observational text**, not an experiment.

---

## Trust score (hand rule)

Not calibrated. Not ML.

- **Corroboration (cap 0.35):** 0 if no evidence lines; else `min(0.35, 0.175 × min(evidence_count, 2))`.
- **Buyer voice (cap 0.45):** `(1 − voxel_evidence_share) × 0.45` when share exists; missing share → 0.
- **Quote clarity (+0.2):** if the row is **not** hedged (small regex list on `evidence_text`).

Clip sum at 1.0. Columns: `outputs/use_cases_long.csv`, summary `outputs/trust_score_summary.csv`.

---

## Trade-offs and what I skipped

To be honest, the **~52% cross-bucket duplication** on quotes made me **drop** my first idea to run a clustering model on the text. I was afraid it would just **cluster our own sales and CS talk** together with a straight face—especially with **one third** of rows voxel-only on evidence. Rules are boring. You can **read** where they break in a PR. That was the trade I made for a 2–3 hour box.

I also did not chase every one-off theme or weird retail/dock keyword collision. I parked retail-adjacent language in a peripheral bucket so the memo could stay on patterns that repeat **across many calls**.

Trust weights are a **stub**—I did not fit them to data. The memo hangs on **flags and call-level dup stats**, not on whether `trust_score` is 0.61 vs 0.64.

**If I had ~10 weeks:** small labeled set with PM, then either a cheap classifier or a few-shot judge with real precision/recall (or macro-F1), plus extractor fixes: speaker channel, quote dedupe, mutual exclusivity on buckets. Same labels could score quote reuse against transcript clips.

---

## If this were a 10-week internship

- Gold labels + measured theme quality.
- Vendor vs customer fields in the extract, not only post-hoc share.
- Pipeline: speaker-filtered demand pass, quote dedupe, tighter safety/nonsafety rules.
- Maybe embeddings + human cluster names, checked on the gold set.

