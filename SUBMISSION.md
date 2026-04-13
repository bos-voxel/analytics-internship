# Submission notes

## What I built

- [`analysis.ipynb`](analysis.ipynb) — loads all 99 JSON files, normalizes labels, builds a ~35-theme canonical taxonomy, audits extraction quality, classifies speakers by email domain (customer vs. Voxel), ranks nonsafety opportunities by customer-voiced breadth, and tracks temporal trends.
- [`MEMO.md`](MEMO.md) — answers the two business questions with specific numbers and evidence.
- [`requirements.txt`](requirements.txt) — Python dependencies.

## Approach

1. **Flatten** each call into one row per use case. Parse speaker email domains to classify evidence as customer-voiced (`@[company].com`) or Voxel-voiced (`@voxelai.com`). This ended up being the most useful signal in the dataset — 34% of rows have only Voxel speakers and look like demo content.

2. **Normalize labels** (lowercase, whitespace collapse) and cluster with `rapidfuzz` (token sort ratio ≥ 85) to find near-duplicates. 659 unique labels compress to 629 clusters — most labels are genuinely distinct, which is itself a finding about the extraction's verbosity.

3. **Canonical taxonomy** via keyword rules (first match wins, ordered most-specific-first). ~35 themes covering safety hazards, platform workflows, and adjacent opportunities. Only 35 of 702 rows (5%) fall through to `generic_other` — these are genuinely scattered one-offs.

4. **Quality audit** with five checks: cross-bucket label duplication (26% of calls), empty nonsafety buckets (22%), thin evidence (15% of rows), label-quote overlap heuristic (14%), and generic platform-mechanics patterns (17 rows).

5. **Opportunity ranking** by customer-voiced call breadth — distinct calls where a customer (not a Voxel rep) actually speaks to the topic. This reorders the rankings meaningfully vs. raw counts.

6. **Temporal trends** — split at median date (July 2023) to see what's growing. Security, incident investigation, and operational efficiency are rising. Reporting/analytics and coaching are declining — mature topics, not fresh demand.

## Key judgment calls

- **Speaker domain as proxy for demand.** Not perfect — a customer could be silent while a Voxel rep describes exactly what they asked for. But it's the best signal available in the data and filters out obvious demo walkthroughs.
- **First-match-wins keyword taxonomy.** Imperfect by design — some labels could fit multiple categories. I prioritized specific hazard types before broad categories to minimize misclassification. The alternative (embeddings, LLM-based classification) would be more accurate but harder to audit.
- **"Opportunity" means customer-initiated, not just frequent.** A theme mentioned in 38 calls where half the evidence comes from Voxel reps is a weaker signal than a theme in 5 calls where 80% is customer-initiated.

## Tools

Python 3, pandas, rapidfuzz, matplotlib/seaborn, Jupyter. Cursor was used for coding assistance — all findings were validated against actual notebook outputs and quote spot-checks.
