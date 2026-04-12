# Nonsafety signal from extractions — memo

**To:** Voxel leadership (CTO)  
**Re:** Take-home — anonymized call extractions  
**Date:** April 12, 2026  

## Executive summary

Roughly a third of extracted use-case rows cite only Voxel-side speakers in the evidence lines. That does not make the row “false,” but it often reads as enablement or pitch, not confirmed buyer pull. I treated the JSON as a noisy lead list, not a CRM of demand.

The safety versus nonsafety split is mechanically messy: among calls that have at least one extracted row, about 52% show the same normalized quote string attached to both a safety and a nonsafety use case in that call (`outputs/call_level_dup_rates.csv`, definition in `SUBMISSION.md`). That inflates how “distinct” nonsafety problems look unless you dedupe or reconcile buckets—ontology and extraction hygiene, not a substitute for transcript-level hallucination claims.

Voxel’s edge is computer vision on cameras customers already paid to install. The highest-leverage product story in this slice is reusing that footprint for operational telemetry (dock and yard behavior) under the same procurement motion as safety. A close second is enterprise-scale visibility and accountability—not “we need an API” in the abstract, but how multi-site leadership compares sites and holds operators responsible. A third thread that shows up in the rules and in the data is cost and risk: shrink, claims, and incident documentation where video becomes the system of record for finance and insurance conversations.

Artifacts: code and reproducibility in `analyze_calls.py` and `SUBMISSION.md`; tables and figures under `outputs/`.

---

## What is broken in the extract (and what I measured)

Cross-bucket quote reuse: 52.2% of calls with ≥1 row (`call_level_dup_rates.csv`). Same label in both buckets: 26.1% of those calls. Voxel-only evidence lines: 32.8% of rows. Hedged phrasing in evidence text (regex screen): 31.8% of rows. Seven of 99 JSON files on disk have zero safety and zero nonsafety use cases.

To audit the 52% number yourself, run `python analyze_calls.py --list-dup-calls` and spot-check those `call_id` values in the raw JSON: the script flags a call when the exact same normalized quote appears on at least one safety row and one nonsafety row.

Double-counting matters for roadmap math. If one customer utterance is filed twice, theme counts and “unique nonsafety asks” tilt upward without a matching increase in real breadth.

Row-level flag rates and charts: `outputs/quality_flag_rates.csv`, `outputs/fig_quality_flags_pct.png`. Per-row trust triage: `trust_score` on `outputs/use_cases_long.csv` and distribution in `outputs/trust_score_summary.csv`. I did not recompute theme denominators or Top 3 rankings on a high-trust-only subset.

---

## How I bucketed nonsafety (heuristic, not ground truth)

Nonsafety labels are almost all unique strings. I assigned one theme per row with an ordered keyword table in code (`THEME_RULES` in `analyze_calls.py`). I also ran TF-IDF on label plus description only (quotes excluded) and exported top terms per theme to `outputs/theme_tfidf_top_terms.csv` as a sanity check on whether the buckets pick up coherent language.

Among 92 calls with at least one extracted row, nonsafety themes by distinct calls include: other_or_mixed (41), analytics_dashboards_benchmarks (28), integrations_data_export (21), actions_coaching_adoption (19), reporting_executive_stakeholders (16), inventory_security_loss (13), alert_tuning_scoping_fidelity (9), dock_door_loading_ops (9), cost_risk_financial_proof (7), pit_parking_flow_idle (6). Full table: `outputs/nonsafety_theme_distinct_calls.csv`.

I grouped peripheral retail or customs-style language into `peripheral_commerce_customs_adjacent` (5 distinct calls) and did not elevate it to a top bet; it is stylistically thin relative to the core industrial camera story. A retailer mention of “dry dock” congestion can land in dock rules by keyword overlap—that is an explicit tradeoff of avoiding brand-specific hacks in a two-hour ruleset.

---

## Three bets (ordered for Voxel’s CV plus GTM)

### 1. Dock doors, dwell, and loading-area telemetry (first)

Buyers already discuss open-door duration, dock plates, loading behavior, and turnaround—often adjacent to pedestrian and PIT safety programs that justified the cameras.

Why it fits Voxel: the same fixed camera network that sells on safety can produce dwell, turnaround, and flow metrics operations leaders care about. That is “safety budget, operations outcome,” which is an honest ROI expansion story for a vision product, not a generic SaaS feature.

In this extract, dock_door_loading_ops hits 9 distinct calls; pit_parking_flow_idle adds 6 for a fuller yard picture. I keep them separate in the taxonomy but pair them narratively.

### 2. Enterprise governance: rollups, benchmarks, and delivery into their stack (merged “dashboard + API”)

Buyers talk about cross-site views, heatmaps, boards, adoption of coaching workflows, and getting data into BI, ticketing, or email—so leadership is not trapped in another siloed portal.

Why it fits Voxel: the product question is not “do we ship REST endpoints.” It is whether a pilot in one plant can become a governed, comparable program across dozens of sites—where executives see variance, name underperformers, and wire alerts into systems that already pass security review. Integrations and exports are how that story survives procurement, not an end in themselves.

Theme spread: analytics_dashboards_benchmarks (28 calls), integrations_data_export (21), reporting_executive_stakeholders (16), plus overlapping adoption language in actions_coaching_adoption (19). Many rows still skew Voxel-led on evidence; I used call spread and spot checks, not row counts alone.

### 3. Cost, risk, and “video as proof” (claims, shrink, liability)

The rules pick up shrink, property damage, workers’ comp, premiums, and claims language. That cluster is smaller than analytics or dock in distinct calls (7 here) but strategically sharp: it ties footage to dollars and external stakeholders (insurers, legal, finance), not only EHS.

Why it fits Voxel: vision outputs that timestamp and package evidence reduce dispute cost. It is a credible upsell path once trust in alerts and retention policy is solid.

---

## Pipeline fixes I would prioritize before more taxonomy tuning

Speaker-aware extraction: today, internal `@voxelai.com` lines are useful for training customers but poison for “what did the buyer ask for” if they are weighted like customer speech. A practical first step is to run demand mining on customer-attributed quotes only—or to tag vendor monologue separately—before LLM summarization. That aligns with the high rate of Voxel-only evidence rows.

Quote-level hygiene: enforce mutual exclusivity between safety and nonsafety at extraction time, or reject a nonsafety use case that reuses evidence quotes already bound to a safety row. Add a published `quote_conflict` field and sample weekly against audio to measure bucket disagreement.

Sampling metrics: track cross-bucket duplicate rate, duplicated labels per call, and reviewer minutes per 100 calls. Success is a falling duplicate rate with stable coverage, not a prettier spreadsheet alone.

---

## Artifacts

- [`analyze_calls.py`](analyze_calls.py)  
- [`SUBMISSION.md`](SUBMISSION.md)  
- [`outputs/`](outputs/) — includes `theme_tfidf_top_terms.csv`, `trust_score_summary.csv`, figures `fig_*.png`  
