# Memo — nonsafety signal from call extractions

**To:** Voxel leadership (CTO)  
**Re:** Take-home — anonymized call extractions  
**Date:** April 12, 2026  

## Bottom line

Ship depth on **dock and loading-area vision analytics** next. That is the bet I would fund first: it reuses installed cameras, speaks the language of throughput and dwell that operations owns, and turns the initial safety purchase into a retention story. **Enterprise governance** (rollups, benchmarks, exports into BI and workflow tools) is second—without it, pilots stall at the plant wall. **Video-as-proof for cost and risk** (claims, shrink, liability) is third: high leverage where it lands, thinner in this slice, better as a packaged upsell once alert trust is proven.

The extract itself is noisy. **52.2%** of calls with any rows reuse the **same normalized quote** under both safety and nonsafety buckets in that call (`outputs/call_level_dup_rates.csv`). **32.8%** of rows cite **only** `@voxelai.com` speakers in evidence. Treat nonsafety row counts as **directional**, not as a ranked backlog of distinct customer problems—until dedupe and speaker-aware extraction land.

Code, method, and outputs: `analyze_calls.py`, `SUBMISSION.md`, `outputs/`.

---

## Data quality warning: cross-bucket contamination

More than half of calls with any extracted rows show **cross-bucket quote reuse** in this sample: one normalized quote string attached to both safety and nonsafety use cases in the same call. That breaks the ontology you want for roadmap sizing. Separately, **26.1%** of calls (with rows) repeat a **label** across buckets (`outputs/call_level_dup_rates.csv`)—another sign the extractor is not enforcing mutual exclusivity.

Verify the headline rate: `python analyze_calls.py --list-dup-calls`, then open a few of those JSONs and match the exact quote text across safety and nonsafety rows.

Row flags and charts: `outputs/quality_flag_rates.csv`, `outputs/fig_quality_flags_pct.png`. I did not re-cut theme tables on a high-trust-only subset.

---

## Low trust scores: sales noise, not just “bad quotes”

`trust_score` in `outputs/use_cases_long.csv` is a triage rubric (see `SUBMISSION.md`). **Low scores cluster around three realities:**

1. **Voxel-only evidence** — The nonsafety “use case” is often anchored on CS or AE narration. That reads as **feature tour**, not buyer pain, unless a customer line corroborates it. At **32.8%** voxel-only rows, a large slice of “nonsafety demand” in the raw table is **enablement transcript**, not confirmed pull.

2. **Hedged quotes** — **31.8%** of rows hit a simple hedge regex on `evidence_text`. Some are innocent; many signal the model or the meeting was **speculating**, which is the wrong tier for capital decisions.

3. **Thin or missing evidence** — Empty evidence lines are rare here; **very short substantive quotes** are also rare in the flag I used (`outputs/quality_flag_rates.csv`). When that flag fires, I downgrade how much I lean on the quote as proof the label matches what was said.

This is separate from README-style **hallucination** (fabricated speech). What shows up instead is **bucket bleed** plus **vendor-heavy attribution**—still fatal if you mistake it for a sorted product backlog.

---

## How I bucketed nonsafety (fast rules, not taxonomy science)

Labels are almost unique. I used an ordered keyword table in `analyze_calls.py` plus a TF-IDF audit on label+description only (`outputs/theme_tfidf_top_terms.csv`).

I **isolated and deprioritized** peripheral retail / food-hygiene / customs-style hits into `peripheral_commerce_customs_adjacent` so the memo stays anchored on **warehouse and industrial ROI**, where Voxel’s GTM is concentrated today—not because those calls are worthless, but because they are a different ICP fight in this sample.

Among **92** calls with ≥1 row: other_or_mixed (41 distinct calls), analytics_dashboards_benchmarks (28), integrations_data_export (21), actions_coaching_adoption (19), reporting_executive_stakeholders (16), inventory_security_loss (13), alert_tuning_scoping_fidelity (9), dock_door_loading_ops (9), cost_risk_financial_proof (7), pit_parking_flow_idle (6). Full file: `outputs/nonsafety_theme_distinct_calls.csv`.

---

## Bet 1 — Dock and yard: safety buys the door; operations earns the renewal

Customers fund the first cameras with **safety and compliance** language. Renewal and expansion go to whoever proves **hours, turns, and dollars** on the floor. Dock doors, open duration, plate behavior, and adjacent PIT/yard flow are already adjacent to the safety programs that justified the install—so you are not asking for a second camera budget; you are asking ops to **consume** what safety already bought.

I am not claiming a measured **15%** turnaround lift from this JSON. I am stating the **purchase logic**: execs sign for risk reduction; plant managers keep paying when the same feed answers “why are we slow at the door?” **9** distinct calls hit dock rules here; **6** more sit in pit/parking/flow—I keep them split in data but sell them together.

---

## Bet 2 — Enterprise governance: not “build an API,” make pilots governable

Cross-site boards, heatmaps, adoption of coaching, and **pipes into BI, tickets, and email** show up across **28 + 21 + 16 + 19** calls in the related themes. The product outcome is not a checkbox integration list. It is **accountability**: corporate can compare sites, name variance, and force action without exporting screenshots. Exports and APIs are how that survives IT review—not the strategy.

Evidence still skews Voxel-led on many rows; I weighted **breadth across calls** and spot-checked buyer language, not raw row volume.

---

## Bet 3 — Cost, risk, proof: smaller footprint, sharp wedge

Shrink, damage, comp, premiums, and claims language map to **7** distinct calls in this extract. Narrower than dock or analytics, but the buyer is often **finance or legal**, not only EHS—video with timestamps becomes the **record** for disputes. Package this after core alert quality and retention policy are trusted.

---

## Pipeline: fix attribution before you tune more labels

Strip or **segment** `@voxelai.com` monologue before you mine “customer asks.” Run demand scoring on **customer-attributed quotes** first; keep internal lines for onboarding analytics separately.

Enforce **quote-level exclusivity** across safety vs nonsafety (or emit `quote_conflict`). Sample weekly against audio: track duplicate-quote rate, duplicated labels per call, reviewer minutes per 100 calls. If those metrics do not move, prettier theme tables are theater.

---

## Artifacts

- [`analyze_calls.py`](analyze_calls.py)  
- [`SUBMISSION.md`](SUBMISSION.md)  
- [`outputs/`](outputs/) — `theme_tfidf_top_terms.csv`, `trust_score_summary.csv`, `fig_*.png`  
