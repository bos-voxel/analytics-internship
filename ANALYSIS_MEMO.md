# Memo — nonsafety signal from call extractions

**To:** Voxel leadership (CTO)  
**Re:** Take-home — anonymized call extractions  
**Date:** April 12, 2026  

## What I think the data is actually saying

I went through bucket overlap, who shows up in the evidence lines, and how often themes hit **different calls** (not just row counts). The picture is messy. Still, one nonsafety thread keeps coming back in a way that fits what Voxel already sells: **dock and loading-area analytics** on **cameras that are already there**. No second hardware ask. Same footprint as the safety pitch.

Second: **rollups, benchmarks, and pushing signal into BI / tickets / email**—so a pilot in one plant does not die as a one-off dashboard. Third: **video as proof** for shrink, claims, comp—that shows up in **fewer** calls in this slice, but when it shows up the buyer voice often sounds like finance or legal, not only EHS. I rank it third here because of **how thin it is in this extract**, not because it is unimportant long term.

The extract fights you. **52.2%** of calls that have any rows reuse the **exact same normalized quote** on both a safety row and a nonsafety row in that call—see `outputs/call_level_dup_rates.csv`. **32.8%** of all rows have **only** `@voxelai.com` speakers in evidence. I would not treat nonsafety row counts as a clean backlog of unique customer problems until dedupe and attribution get better.

How I built this: `analyze_calls.py`, `SUBMISSION.md`, everything under `outputs/`.

---

## Cross-bucket mess

More than half of calls with extractions have **cross-bucket quote reuse** (definition in `SUBMISSION.md`). Same quote string, two buckets. That is bad if you want “how many distinct nonsafety asks.” **26.1%** of calls (with rows) also repeat a **label** across buckets—same idea, the split is leaky.

Want to sanity-check the 52%? Run `python analyze_calls.py --list-dup-calls`, pick a few IDs, open the JSON, match the quote text yourself.

Flags and charts: `outputs/quality_flag_rates.csv`, `outputs/fig_quality_flags_pct.png`. I did not rebuild theme tables using only high-trust rows.

---

## Trust score = what is low and why

`trust_score` is a hand rule for triage—formula in `SUBMISSION.md`, column in `outputs/use_cases_long.csv`. Low scores usually mean one of three things I could actually flag in code:

1. **Voxel-only evidence.** CS/AE talking through a feature. Not the same as a buyer saying “we need this.” **32.8%** of rows are voxel-only. A big chunk of “nonsafety demand” in the raw table is really **internal + training airtime**.

2. **Hedged quotes.** Simple regex on `evidence_text`: **31.8%** of rows. Sometimes fine. Sometimes the label is stronger than the quote.

3. **Very short quotes** after you strip empties. Almost nobody hits my flag in this run (`outputs/quality_flag_rates.csv`). When they do, I do not lean on the quote hard.

This is **not** the same as “the model invented a sentence” (I have no transcript to check). It is **bucket bleed + who spoke**. Still enough to fool you if you sort the CSV and call it a roadmap.

---

## Themes (quick)

Labels are basically unique per row. I used ordered keyword rules in `analyze_calls.py` plus TF-IDF on label+description only (`outputs/theme_tfidf_top_terms.csv`) to see if buckets share words.

Retail / food hygiene / customs-type hits go to `peripheral_commerce_customs_adjacent` on purpose. Not trash. Just a **different ICP** than the warehouse story I focus on below.

**92** calls with ≥1 row. Distinct calls by theme (top of the list): other_or_mixed 41, analytics_dashboards_benchmarks 28, integrations_data_export 21, actions_coaching_adoption 19, reporting_executive_stakeholders 16, inventory_security_loss 13, alert_tuning_scoping_fidelity 9, dock_door_loading_ops 9, cost_risk_financial_proof 7, pit_parking_flow_idle 6. Full CSV: `outputs/nonsafety_theme_distinct_calls.csv`.

---

## Opportunity 1 — Dock / yard

In the text, **safety and compliance** is how people talk about **buying** cameras. The nonsafety lines I care about often sound like **ops**: doors, plates, dwell, yard flow—same physical area as the safety use cases that got the budget.

My read: if Voxel helps with **dock and loading decisions** on that same feed, you give ops a reason to **keep** spending without asking for a second camera capex line. I am **not** pulling a turnaround % from this JSON. I am connecting **wording in the rows** to **how I think budgets work on the customer side.** **9** calls hit dock rules; **6** more in pit/parking/flow. Split in the data, one story in the memo.

---

## Opportunity 2 — Governance / delivery

Boards, heatmaps, coaching, “export to BI,” tickets, email—themes **28 + 21 + 16 + 19** distinct calls in the related buckets. I read that as: corporate needs **comparable** signal across sites, not another silo. APIs and exports are **how** it passes IT, not the whole strategy.

Evidence is still Voxel-heavy on lots of rows. I used **call spread** and spot checks, not who shouted loudest by row count.

---

## Opportunity 3 — Cost / risk / proof

**7** distinct calls here. Smaller than dock or analytics in this file. Worth naming because the language often points at **money and disputes**, not only safety culture. I would want more time (and cleaner quotes) before I sized it next to the first two.

---

## Pipeline (if I could only fix two things)

**Split speaker roles** before you mine “customer asks.” Down-weight or separate `@voxelai.com` lines. Keep them for onboarding analytics if you want—just do not treat them like buyer demand in the same pass.

**Quote-level rules** across safety vs nonsafety, or ship a `quote_conflict` flag. Sample against audio. If duplicate-quote rate does not move, renaming themes is lipstick.

---

## Artifacts

- [`analyze_calls.py`](analyze_calls.py)  
- [`SUBMISSION.md`](SUBMISSION.md)  
- [`outputs/`](outputs/) — `theme_tfidf_top_terms.csv`, `trust_score_summary.csv`, `fig_*.png`  
