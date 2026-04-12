# Nonsafety signal, extraction trust, and where to place the next product bets

**To:** Voxel leadership (CTO)  
**Re:** Take-home — anonymized call extractions  
**Date:** April 12, 2026  

Treat this JSON as **directional voice-of-customer**, not a clean demand ledger: cross-bucket **quote reuse is pervasive**, many rows lean on **internal** evidence lines, and a third of quotes carry **hedged** wording. I still imposed a nonsafety **theme taxonomy**, added a transparent **trust score** per row (heuristic, not a model—see `outputs/trust_score_summary.csv`), and anchored product bets on **three adjacencies** that show up across many accounts and fit how pilots turn into **governance, integration, and ops expansion**.

---

## The data quality problem

| Issue | What we measured | Why you should care |
|--------|------------------|---------------------|
| Cross-bucket quote reuse | **52.2%** of calls that have ≥1 row | The safety vs nonsafety split stops being a reliable ontology; counts double-count and prioritization skews. |
| Same label in both buckets | **26.1%** of those calls | Suggests missing de-duplication or inconsistent bucketing rules in the extractor. |
| Voxel-only evidence | **32.8%** of all rows | Often enablement or roadmap talk, not confirmed buyer pull—**do not** read as demand intensity without customer lines. |
| Hedged wording in quotes | **31.8%** of rows | Not automatically wrong, but warrants a lower confidence tier for roadmap bets. |
| Empty files | **7 / 99** JSON files have zero safety and zero nonsafety rows | Pipeline or upstream coverage gap—track separately from row-level noise. |

**When I trust a row:** customer-attributed evidence, multiple lines pointing at the same claim, and quotes that actually support the label without overreach. Everything else is triage. The **`trust_score`** column in `outputs/use_cases_long.csv` packages that intuition into a 0–1 heuristic (evidence depth capped, customer share of speakers, bonus when quotes are not hedged). I **did not** drop rows below any threshold or recompute Top 3 themes from a high-trust subset—the score is for **interpretation and examples**, not for changing denominators.

Row-level rates and charts: `outputs/quality_flag_rates.csv`, `outputs/fig_quality_flags_pct.png`. Cross-bucket definition: within one `call_id`, the same normalized quote string appears on at least one safety row and one nonsafety row (`outputs/use_cases_long.csv`).

**Roadmap risk from double-counting:** The same normalized quote appearing under **both** buckets is best read as **ontology / de-duplication failure** in the extract (and inconsistent bucketing rules), not as proof of “hallucinated” speech. If you ignore it, **nonsafety theme counts and “unique problem” tallies can look larger than the underlying customer asks**—so roadmap prioritization skews toward **double-counted demand**, separate from the README’s concern about **unverifiable** extract quality without full transcripts.

---

## How I structured the mess (without pretending the labels are ground truth)

Nonsafety `label` strings are almost all unique, so I imposed **one theme per row** using a single **ordered rule table** (`THEME_RULES` in `analyze_calls.py`) over `label + description + evidence`. That is a heuristic, not a discovered taxonomy.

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

**Why Voxel should care:** This is the path from **pilot footprint** to **enterprise governance**: a durable way leadership judges safety and ops performance **across sites**, which is where contracts deepen after the first install—not a chart for its own sake.

**Caveat:** Some rows are still vendor-led; I weighted themes by **spread across calls** and checked for buyer voice where possible.

### 2. APIs, BI exports, and ticket / LMS workflow integration

**What buyers are doing:** They ask for **feeds into incident systems**, BI layers, and ways leadership does **not** have to live inside another portal.

**Why Voxel should care:** Every standalone UI is friction. Feeds, exports, and deep links that **terminate in systems customers already run** shorten security review and procurement cycles relative to “another pane of glass.”

**Caveat:** Integration depth varies; this is directionally strong in the extract, not a signed enterprise architecture.

### 3. Dock doors, open duration, loading-area operational telemetry

**What buyers are doing:** Concrete talk about **doors staying open**, turnaround expectations, and loading behavior adjacent to pedestrian / PIT programs.

**Why Voxel should care:** Safety budget is real; **operational line items often have more headroom**. The same camera footprint can support **throughput and dwell** stories next to compliance—i.e. a **safety-led wedge** with credible **ops-side ROI** language for expansion conversations.

**Caveat:** **9** distinct calls in this theme here; I pair it with **6** in PIT parking / idle / flow for a fuller “yard and dock” picture but keep them separate in the taxonomy.

---

## Fixing the pipeline—not just the spreadsheet

The duplicate-quote rate is too high to fix only with a downstream “conflict queue,” though **quote-level de-duplication** with a `quote_conflict` flag and **lightweight human review** is still worth shipping.

**Upstream:** The extractor likely needs **mutually exclusive** instructions for safety vs nonsafety (or a second pass that **refuses** to emit a nonsafety use case whose evidence quote was already attached to a safety row). Pair that with **sampling**: e.g. 10 calls/week double-reviewed against transcript to measure **bucket disagreement** and **quote reuse**. Success metrics: lower cross-bucket duplicate rate, fewer duplicated labels per call, and stable reviewer minutes per 100 calls.

---

## Artifacts

- Code: [`analyze_calls.py`](analyze_calls.py)  
- Method / reproducibility: [`SUBMISSION.md`](SUBMISSION.md)  
- Outputs: [`outputs/`](outputs/) — includes `theme_tfidf_top_terms.csv` for theme audits and `trust_score_summary.csv` for row-trust distribution  
