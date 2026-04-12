# Memo: Nonsafety / adjacent signals in customer calls & trust in extraction

**To:** Voxel CTO / Research & Analytics hiring team  
**Date:** April 12, 2026  
**Subject:** Themes in anonymized extractions, quality risks, and three adjacent opportunities

---

## Executive summary

Across **99** anonymized call JSON files, **702** extracted use-case rows appear (**471** safety, **231** nonsafety). **Seven** files contain **no** safety or nonsafety rows at all—an immediate data-quality signal for the pipeline or upstream transcript coverage.

Nonsafety labels are highly fragmented (hundreds of unique strings), so the practical move is a **cleaned thematic view** rather than trusting raw labels. After grouping nonsafety rows into **transparent keyword themes**, three adjacent opportunity clusters stand out by **how many distinct calls** they touch while still showing **customer-attributed evidence**: **multi-site analytics & boards**, **API / BI / workflow integrations**, and **dock-door + loading-area operational telemetry** (often tangled with safety).

On trust: **more than half** of calls with extractions show **the same underlying quote supporting both a safety and a nonsafety use case**, and **roughly one-third** of all rows rely on **Voxel-only** evidence lines. Treat the JSON as **directional intelligence that needs triage**, not as a ground-truth CRM of customer needs.

---

## 1. Cleaned, normalized view

**Mechanical layer.** Each row carries `call_id`, bucket (`safety` / `nonsafety`), original `label` / `description`, joined evidence, evidence count, and `voxel_evidence_share`.

**Thematic layer (nonsafety-focused).** I assigned one **theme** per row using ordered keyword rules over the full text blob (`label + description + evidence`). This collapses the long tail of unique labels into interpretable buckets. Distinct calls per theme (nonsafety rows only), sorted by reach:


| Theme (short label)              | Distinct calls (of 92 with ≥1 row) |
| -------------------------------- | ---------------------------------- |
| other_or_mixed                   | 41                                 |
| analytics_dashboards_benchmarks  | 28                                 |
| integrations_data_export         | 21                                 |
| actions_coaching_adoption        | 19                                 |
| reporting_executive_stakeholders | 16                                 |
| inventory_security_loss          | 13                                 |
| alert_tuning_scoping_fidelity    | 9                                  |
| dock_door_loading_ops            | 8                                  |
| cost_risk_financial_proof        | 7                                  |
| pit_parking_flow_idle            | 6                                  |


Full tables: `outputs/nonsafety_theme_distinct_calls.csv`, `outputs/use_cases_long.csv`. Charts: `outputs/fig_nonsafety_theme_counts.png`, `outputs/fig_use_cases_per_call_dist.png`.

**Cross-bucket duplication.** In **52.2%** of calls that have rows, at least one **normalized quote** supports both a safety and a nonsafety extraction. **26.1%** of those calls repeat the **exact same label string** across buckets. Example pattern (already in README guidance): dock-plate coverage discussed once, emitted twice.

---

## 2. Main quality issues (what breaks trust)


| Issue                             | Scale (automated)            | Why it matters                                                                                                        |
| --------------------------------- | ---------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| **Cross-bucket duplicate quotes** | **52.2%** of calls with rows | Undermines the safety vs nonsafety ontology; inflates counts and confuses prioritization.                             |
| **Same label in both buckets**    | **26.1%** of calls with rows | Suggests missing de-duplication or inconsistent bucketing rules.                                                      |
| **Voxel-only evidence**           | **32.8%** of all rows        | Often reflects **enablement or roadmap narration**, not confirmed customer pull—must not be read as demand intensity. |
| **Hedged language in evidence**   | **31.8%** of rows            | Not automatically wrong, but a **confidence discount** when prioritizing roadmap bets.                                |
| **Empty extractions**             | **7 / 99** files             | Pipeline failure, empty transcript, or filtering—needs monitoring separate from per-row quality.                      |


Row-level rates are in `outputs/quality_flag_rates.png` / `.csv`. **Bottom line:** trust the extractions when (a) **customer speakers** appear, (b) **multiple distinct evidence lines** reinforce the same claim, and (c) the **quote substantiates the label** without overreach. Otherwise: **triage or human review**.

---

## 3. Top 3 nonsafety / adjacent opportunities (with evidence)

Themes are ranked here by **breadth across calls** plus a **customer voice** check. Quotes are shortened for readability; full text is in `outputs/use_cases_long.csv`.

### A. Multi-site analytics, boards, heatmaps, adoption visibility

- **Opportunity:** Customers want **consistent executive and site-leader views**—cross-site comparisons, heatmaps, and **adoption/usage transparency** so programs scale past a single champion.
- **Why it matters:** Expands Voxel from “alerting tool” to **operating system for safety/ops governance**; supports land-and-expand and exec retention.
- **Reach:** **28** distinct calls with nonsafety rows in this theme (largest structured cluster after the residual `other_or_mixed` bucket).
- **Evidence (illustrative):** On an intro call, the buyer walks through the **all-sites dashboard**, monthly incident counts, and explicitly asks for **site-to-site comparisons** (e.g., whether one location is “wearing PPE better”) to drive **coaching and culture change**. In the extract, that use case appears **twice** (safety + nonsafety buckets with identical evidence)—which is noisy for analytics but **underscores the strength of the signal**.

### B. API, BI, and incident-/LMS- workflow integrations

- **Opportunity:** **Pipe Voxel detections and clips into the customer’s stack**—incident systems, enterprise risk / BI layers, and training (e.g., LMS) so alerts become **closed-loop work**.
- **Why it matters:** Unlocks enterprise IT/security review paths and reduces “another portal” friction; aligns with how EHS and Ops already run.
- **Reach:** **21** distinct calls; a majority of rows still include **non-Voxel** evidence (customer systems vocabulary shows up repeatedly).
- **Evidence (illustrative):** Customers ask whether Voxel can **create work items in an external incident system** automatically and how **broader API access** feeds an **external risk / reporting layer** alongside Voxel’s UI.

### C. Dock doors, open duration, and loading-area operational telemetry

- **Opportunity:** **Door-open duration, turn-time expectations, and loading-area behavior** show up as concrete operational asks adjacent to pedestrian/PIT safety programs.
- **Why it matters:** Uses existing camera footprints for **throughput + loss-control** narratives (energy, dwell, service levels) without a separate sensor stack.
- **Reach:** **8** distinct calls in the dock/door theme; **6** more in PIT parking / idle / aisle-flow (related; kept separate in the taxonomy but strategically adjacent).
- **Evidence (illustrative):** Customers discuss **continuous use of a door** during inbound spikes and want **open-door duration** aligned to **realistic turnaround times**, not generic alerting.

**Uncertainty (explicit):** Theme rules are **heuristic**; `other_or_mixed` remains large (**41** calls), so the long tail still hides **novel** adjacencies (retail/food/customs-like rows were bucketed separately and are **not** promoted to Top 3 here because they are **sparse** relative to core industrial themes).

---

## 4. One practical workflow improvement

**Implement quote-level de-duplication with a conflict queue before publishing extractions.**

When the **same normalized quote** is attached to more than one use case—or to **both** buckets—auto-flag `**quote_conflict`** and route to a **lightweight human review** (or collapse to a **single primary** use case with secondary tags). Measure success by **(1)** drop in cross-bucket duplicate rate, **(2)** reduction in duplicated labels per call, and **(3)** reviewer minutes per 100 calls.

This directly attacks the highest-frequency structural defect (≈**half** of calls affected) and makes downstream analytics on nonsafety themes **much more trustworthy** without retraining the core model on day one.

---

## Artifacts

- **Code:** `[analyze_calls.py](analyze_calls.py)`  
- **Method / reproducibility:** `[SUBMISSION.md](SUBMISSION.md)`  
- **Outputs:** `[outputs/](outputs/)` (CSVs + PNGs)

