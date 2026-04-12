# Nonsafety signal, extraction trust, and where to place the next product bets

**To:** Voxel leadership (CTO)  
**Re:** Take-home — anonymized call extractions  
**Date:** April 12, 2026  

The JSON is useful, but it is not clean enough to treat as a CRM of customer demand. **More than half** of calls with any extractions reuse the **same normalized quote** under both a “safety” and a “nonsafety” use case. **About one-third** of rows cite **only Voxel-side** speakers in the evidence lines. I still pulled signal out: I bucketed nonsafety rows into themes, sanity-checked the worst failure modes, and focused recommendations on three adjacencies that recur across accounts and map to how enterprise deals actually expand.

---

## The data quality problem

| Issue | What we measured | Why you should care |
|--------|------------------|---------------------|
| Cross-bucket quote reuse | **52.2%** of calls that have ≥1 row | The safety vs nonsafety split stops being a reliable ontology; counts double-count and prioritization skews. |
| Same label in both buckets | **26.1%** of those calls | Suggests missing de-duplication or inconsistent bucketing rules in the extractor. |
| Voxel-only evidence | **32.8%** of all rows | Often enablement or roadmap talk, not confirmed buyer pull—**do not** read as demand intensity without customer lines. |
| Hedged wording in quotes | **31.8%** of rows | Not automatically wrong, but warrants a lower confidence tier for roadmap bets. |
| Empty files | **7 / 99** JSON files have zero safety and zero nonsafety rows | Pipeline or upstream coverage gap—track separately from row-level noise. |

**When I trust a row:** customer-attributed evidence, multiple lines pointing at the same claim, and quotes that actually support the label without overreach. Everything else is triage.

Row-level rates and charts: `outputs/quality_flag_rates.csv`, `outputs/fig_quality_flags_pct.png`. Cross-bucket definition: within one `call_id`, the same normalized quote string appears on at least one safety row and one nonsafety row (`outputs/use_cases_long.csv`).

---

## How I structured the mess (without pretending the labels are ground truth)

Nonsafety `label` strings are almost all unique, so I imposed **one theme per row** using **ordered keyword rules** over `label + description + evidence` (see `analyze_calls.py`). That is a heuristic, not a discovered taxonomy.

To show the buckets are not arbitrary names, I also ran **TF-IDF on label+description only** (quotes excluded to avoid circularity) and exported **top terms per theme** to `outputs/theme_tfidf_top_terms.csv`. Rule boundaries stay in code; the CSV is the audit trail.

**Nonsafety themes by distinct calls** (of **92** calls with ≥1 extracted row):

| Theme | Distinct calls |
|--------|----------------|
| other_or_mixed | 41 |
| analytics_dashboards_benchmarks | 28 |
| integrations_data_export | 21 |
| actions_coaching_adoption | 19 |
| reporting_executive_stakeholders | 16 |
| inventory_security_loss | 13 |
| alert_tuning_scoping_fidelity | 9 |
| dock_door_loading_ops | 9 |
| cost_risk_financial_proof | 7 |
| pit_parking_flow_idle | 6 |

Full tables: `outputs/nonsafety_theme_distinct_calls.csv`, `outputs/use_cases_long.csv`. Theme counts: `outputs/fig_nonsafety_theme_counts.png`.

**Judgment call:** I grouped **peripheral commerce / customs / merchandising-style** asks into `peripheral_commerce_customs_adjacent` (**5** distinct calls in this slice—see theme file). I **did not** promote that cluster to Top 3. Voxel’s core motion is industrial camera AI; chasing thin, stylistically different verticals in this sample would dilute roadmap focus. One row that mentions a retailer’s “dry dock” congestion may land in `dock_door_loading_ops` by keyword overlap—that is an explicit tradeoff of **not** hard-coding brand names in rules.

---

## Three strategic adjacencies (what to sell next, and why Voxel should own them)

### 1. Cross-site dashboards, boards, heatmaps, adoption visibility

**What buyers are doing:** They talk about **all-sites views**, comparing locations, and whether usage and coaching are sticking—not just raw alerts.

**Why Voxel should care:** This is the path from “pilot cameras” to **enterprise governance**: one system of record for how safety (and ops) performance is judged across sites. That is the stuff of **expansion, net retention, and upsell**—not a chart for its own sake.

**Caveat:** Some rows are still vendor-led; I weighted themes by **spread across calls** and checked for buyer voice where possible.

### 2. APIs, BI exports, and ticket / LMS workflow integration

**What buyers are doing:** They ask for **feeds into incident systems**, BI layers, and ways leadership does **not** have to live inside another portal.

**Why Voxel should care:** Every standalone UI is friction. If alerts and clips **terminate in their existing workflow**, IT and EHS sign-off gets easier and the product stops competing with “tools we already bought.”

**Caveat:** Integration depth varies; this is directionally strong in the extract, not a signed enterprise architecture.

### 3. Dock doors, open duration, loading-area operational telemetry

**What buyers are doing:** Concrete talk about **doors staying open**, turnaround expectations, and loading behavior adjacent to pedestrian / PIT programs.

**Why Voxel should care:** Safety budget is real; **operations budget is often larger**. The same camera footprint can support **throughput and dwell narratives** with near-zero incremental hardware cost—i.e. a credible **ROI** story next to compliance.

**Caveat:** **9** distinct calls in this theme here; I pair it with **6** in PIT parking / idle / flow for a fuller “yard and dock” picture but keep them separate in the taxonomy.

---

## Fixing the pipeline—not just the spreadsheet

The duplicate-quote rate is too high to fix only with a downstream “conflict queue,” though **quote-level de-duplication** with a `quote_conflict` flag and **lightweight human review** is still worth shipping.

**Upstream:** The extractor likely needs **mutually exclusive** instructions for safety vs nonsafety (or a second pass that **refuses** to emit a nonsafety use case whose evidence quote was already attached to a safety row). Pair that with **sampling**: e.g. 10 calls/week double-reviewed against transcript to measure **bucket disagreement** and **quote reuse**. Success metrics: lower cross-bucket duplicate rate, fewer duplicated labels per call, and stable reviewer minutes per 100 calls.

---

## Artifacts

- Code: [`analyze_calls.py`](analyze_calls.py)  
- Method / reproducibility: [`SUBMISSION.md`](SUBMISSION.md)  
- Outputs: [`outputs/`](outputs/) — includes `theme_tfidf_top_terms.csv` for theme audits  
