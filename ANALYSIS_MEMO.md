# Memo — nonsafety signal from call extractions

**To:** Voxel leadership (CTO)  
**Re:** Take-home — anonymized call extractions  
**Date:** April 12, 2026  

## Bottom line (how I read the data)

After working through the overlap between buckets, the speaker mix in evidence lines, and how often themes recur **across calls** (not just row counts), **dock and loading-area analytics** looks like the **highest-leverage** nonsafety opportunity relative to Voxel’s core asset—computer vision on **already installed** cameras. The same logic points to a second cluster: **rollups, benchmarks, and getting signals into BI / workflow tools** (what I group as enterprise governance in the memo below). A third thread—**video as proof for cost and risk**—shows up in fewer distinct calls here but ties footage to finance and legal stakeholders; I rank it third mainly on **spread in this slice**, not on long-run strategic value.

The extract is noisy enough that I would treat any ranking as **strong inference**, not a mandate. **52.2%** of calls with any rows show the **same normalized quote** attached to both safety and nonsafety use cases in that call (`outputs/call_level_dup_rates.csv`). **32.8%** of rows cite **only** `@voxelai.com` speakers in evidence. Until dedupe and cleaner attribution land, nonsafety row counts are **directional**, not a unique backlog of customer asks.

Method and outputs: `analyze_calls.py`, `SUBMISSION.md`, `outputs/`.

---

## Cross-bucket contamination (why I distrust raw counts)

In this sample, more than half of calls with extracted rows have **cross-bucket quote reuse**: one normalized quote string appears on at least one safety row and one nonsafety row in the same `call_id`. That makes the safety vs nonsafety split a weak ontology for sizing “how many distinct problems.” Separately, **26.1%** of calls (with rows) repeat a **label** across buckets (`outputs/call_level_dup_rates.csv`), which is consistent with weak mutual exclusivity in extraction, not just random noise.

To **check** the headline duplicate-quote rate: `python analyze_calls.py --list-dup-calls`, then spot-check a few JSON files and match the exact quote text across buckets.

Row-level flags and charts: `outputs/quality_flag_rates.csv`, `outputs/fig_quality_flags_pct.png`. I did not recompute theme tables on a high-trust-only subset.

---

## Low trust scores: what they are picking up

`trust_score` in `outputs/use_cases_long.csv` is a hand-built triage rubric (see `SUBMISSION.md`). **Low scores tend to line up with three patterns I could measure:**

1. **Voxel-only evidence** — When every evidence line is internal, the row often reads like **training or product walkthrough**, not a standalone customer ask, unless a buyer quote corroborates it. **32.8%** of rows are voxel-only; that is a lot of **sales- and CS-heavy** text mixed into “nonsafety demand.”

2. **Hedged quotes** — **31.8%** of rows match a small hedge regex on `evidence_text`. Some are harmless; others read as **tentative** relative to the strength of the label.

3. **Very short substantive quotes** — The flag I used is rare in this run (`outputs/quality_flag_rates.csv`). When it fires, I put less weight on the quote as proof the label tracks what was said.

This is **not** the same problem as README-style **hallucination** (invented speech I cannot verify without audio). It is closer to **bucket bleed** and **who is speaking**—still enough to mislead you if the table is read as a sorted roadmap.

---

## How I bucketed nonsafety

Labels are almost unique, so I used an ordered keyword table in `analyze_calls.py` and a TF-IDF audit on label+description only (`outputs/theme_tfidf_top_terms.csv`) to see whether buckets share vocabulary.

I **pulled** retail / food-hygiene / customs-style language into `peripheral_commerce_customs_adjacent` so the main story stays closer to **warehouse and industrial** language in this sample—those calls are not “noise,” but they point at a different ICP than the core themes I emphasize below.

Among **92** calls with ≥1 row: other_or_mixed (41 distinct calls), analytics_dashboards_benchmarks (28), integrations_data_export (21), actions_coaching_adoption (19), reporting_executive_stakeholders (16), inventory_security_loss (13), alert_tuning_scoping_fidelity (9), dock_door_loading_ops (9), cost_risk_financial_proof (7), pit_parking_flow_idle (6). Full table: `outputs/nonsafety_theme_distinct_calls.csv`.

---

## Opportunity 1 — Dock and yard: what the text suggests about purchase logic

Reading across the extract, **safety and compliance** show up as the natural language for **initial** camera investment. The **ongoing** nonsafety threads I care about here often sound like **operations**: turns, dwell, doors, plates, yard flow—adjacent to the same PIT and pedestrian programs that justified the install.

My inference: improving how those feeds support **dock and loading decisions** is a path to **renewal and expansion without a second hardware budget**, because you are asking operations to use what safety already funded. I am **not** claiming a measured turnaround percentage from this JSON; I am connecting **language in the rows** to **budget line items** I would expect to see on the customer side. **9** distinct calls hit dock rules; **6** more sit in pit/parking/flow—I keep them separate in the CSV but discuss them together here.

---

## Opportunity 2 — Governance and delivery into their systems

Cross-site boards, heatmaps, coaching adoption, and language about **BI, tickets, and email** appear across the analytics, integration, reporting, and adoption-related themes (**28 + 21 + 16 + 19** distinct calls in those buckets). The pattern I take from that is less “ship an API” and more **make pilots legible at corporate scale**: comparable metrics across sites, fewer screenshot workflows, alerts that can live in systems that already passed security review.

Many rows still lean Voxel-heavy on evidence; I leaned on **how many calls** touch a theme and spot-checks of buyer wording, not raw row totals.

---

## Opportunity 3 — Cost, risk, and proof

Shrink, damage, comp, premiums, and claims language map to **7** distinct calls in this extract—**narrower** than dock or analytics here. The reason I still call it out is that the **buyer** in those conversations is often **finance or legal**, not only EHS, and video with timestamps functions as a **record** in disputes. In a longer engagement I would validate how often that shows up **conditional on** alert trust and retention policy; in this pass it is a **smaller but sharp** wedge.

---

## Pipeline (what I would try before more theme rules)

**Speaker attribution:** Separating or down-weighting `@voxelai.com` monologue before mining “customer demand” would directly address the voxel-only row rate. I would keep internal lines for onboarding analytics, but not treat them like buyer quotes in the same scoring step.

**Quote hygiene:** Quote-level exclusivity across safety vs nonsafety (or an explicit `quote_conflict` flag), plus periodic sampling against audio, would give you measurable movement on duplicate-quote rate and duplicated labels—without that, better theme names are mostly cosmetic.

---

## Artifacts

- [`analyze_calls.py`](analyze_calls.py)  
- [`SUBMISSION.md`](SUBMISSION.md)  
- [`outputs/`](outputs/) — `theme_tfidf_top_terms.csv`, `trust_score_summary.csv`, `fig_*.png`  
