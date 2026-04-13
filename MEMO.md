# What's hiding in the nonsafety bucket — and can we trust it?

**To:** Voxel product & research stakeholders
**From:** Take-home submission
**Date:** April 2026

---

## The data at a glance

99 call JSONs, 92 with extracted use cases (7 empty). 702 total extracted rows: 471 safety, 231 nonsafety. Calls span Jan 2022 to Dec 2024.

The extraction pipeline produces labels, descriptions, and evidence quotes with speaker attribution. I used the speaker field and the specific email domain to separate the **customer voice** (`@[company].com`) from **Voxel voice** (`@voxelai.com`). This turns out to be the most important filter in the entire analysis: **only 55.7% of use-case rows have any customer speaker in the evidence.** The remaining 242 rows consist of Voxel reps providing demos, pitches, or training walkthroughs. It would be a mistake to count those instances as actual customer demand.

---

## How much to trust the extraction

There are five issues worth knowing about, roughly in order of impact:

**1. Voxel-only evidence inflates demand signal.** 242 of 702 rows (34%) have evidence quotes from Voxel speakers only. These look like demo walkthroughs or pitch content, not unprompted customer needs. Any theme count that doesn't filter for customer voice will overstate demand.

**2. Cross-bucket duplication is rampant.** In 24 of 92 calls (26%), the exact same label appears in both the safety and nonsafety buckets. Another 2 calls have near-duplicate labels across buckets (fuzzy match ≥ 92). The safety/nonsafety split cannot be taken at face value.

**3. One in five calls has zero nonsafety extractions.** 20 of 92 calls (22%) have an empty `nonsafety_use_cases` array. Some of these are genuinely safety-only conversations, but spot-checking suggests the extractor may also be under-capturing adjacent signal.

**4. Thin evidence is common.** 104 of 702 rows (15%) have only a single quote supporting the label. Another 98 rows (14%) have low token overlap between the label and the quotes — the label claims something the evidence doesn't clearly say.

**5. Generic platform mechanics slip through.** Labels like "video footage retrieval" and "action tracking" describe Voxel's own product features, not customer problems. About 17 rows match obvious patterns, but more are hiding under plausible-sounding labels.

**Bottom line:** The extraction is good enough for thematic scanning — you can identify *what topics come up*. But raw row counts are unreliable as a measure of customer demand. Filtering for customer-voiced evidence and deduplicating across buckets are table-stakes corrections before drawing conclusions.

<img src="customer_voicerate.png" alt="How much to trust the extraction" width="700" />

---

## Top 3 non-safety opportunities

I normalized the 659 unique labels into ~35 canonical themes using keyword rules, then ranked the nonsafety bucket by **customer-voiced call breadth** — the number of distinct calls where at least one customer (not just a Voxel rep) talks about the topic. I also split the data at the median date (July 2023) to see what's growing vs. fading.

### 1. Analytics, reporting, and the "what do we do with this data?" loop

The biggest nonsafety theme by far. **Reporting/analytics** appears in 38 calls, 25 with customer voice. Customers ask about dashboards, trend views, heatmaps, benchmarking, adoption tracking, and telling the data story to leadership. **Coaching/actions** (assign follow-ups, track accountability) appears in 20 calls, 13 customer-voiced. **Alerting/notifications** is smaller (4 calls) but 100% customer-initiated.

Together, these represent customers who already have Voxel's safety detection and are now asking: *how do I operationalize insights across my organization?*

**Caveat:** Reporting/analytics is declining in the recent period (21 → 17 calls). It may be becoming a baseline expectation rather than a fresh opportunity — but it's still what customers talk about most. Coaching/actions is also declining (12 → 8), suggesting these workflows are maturing in the product.

> *"Like for attendance purposes, do you think leadership needs to have a better understanding of how people are coming into the office?"* — customer, Elliot Sutton
>
> *"We use an external system to manage incident workflows."* — customer, Alden Carver

### 2. Operational and P&L value beyond safety KPIs

Customers connect Voxel's cameras to outcomes that finance and ops teams care about: **property damage, product shrink, dock congestion, equipment repair costs, liability exposure, and insurance premiums.** The `property_cost_ops` theme appears in 11 calls (7 customer-voiced, 50%). Adjacent themes reinforce the story: `parking_duration` (7 calls, rising from 2 → 5), `door_monitoring` (8 calls, rising 3 → 5), and `operational_efficiency` — which went from **zero** mentions in the early period to 4 distinct calls recently.

This is the clearest *growth* signal in the data. Customers are starting to ask "what else can these cameras tell me?" beyond safety incident rates.

> *"And to be completely honest with you, I'm evaluating other companies as well, just to..."* — customer, Stevie Yates (cost-sensitive vendor evaluation)
>
> *"From an operational standpoint, you know, over time we can certainly prove out productivity gains."* — customer quote, operational efficiency context

### 3. Security, investigations, and compliance — same cameras, new stakeholders

Three related themes that individually are small but tell a coherent story: **security** (5 calls, 4 customer-voiced at 80%), **incident investigation** (5 calls, 4 customer-voiced at 80%), and **compliance/regulatory** (3 calls, 2 customer-voiced at 67%). Security and investigations are both *growing* — each went from 1 call in the early period to 4 in the recent period. Compliance is smaller and flat-to-declining, but high-stakes when it appears.

The pitch writes itself: *same camera investment, multiple stakeholder wins.* EHS uses it for safety, loss prevention uses it for theft and access control, legal uses it for incident evidence and exoneration, compliance uses it for OSHA documentation.

Security and investigation stand out for high customer-initiation rates — 80% of their evidence comes from customers, not Voxel reps. When these topics come up, it's almost always the customer asking.

> *"We all know that the appropriate film can save me a million dollars."* — customer, on incident evidence
>
> *"Nobody should be in the registers if you're not an employee, that kind of thing. Behind the counters."* — customer, on access control

![Nonsafety themes: total vs customer-voiced call breadth](nonsafety_theme_ranking.png)

---

## One practical improvement

**Add speaker-aware confidence scoring to the extraction pipeline's output.**

Each extracted use case already carries evidence with speaker attribution. A lightweight post-processing step could:

1. **Tag each use case as customer-voiced or Voxel-only** based on whether any evidence quote comes from a non-`@voxelai.com` speaker.
2. **Flag cross-bucket collisions** — if the same or fuzzy-similar label appears in both safety and nonsafety for the same call, mark it for review instead of duplicating silently.
3. **Attach a confidence score** combining: evidence count (more quotes = more signal), customer voice (customer-initiated > Voxel-pitched), and label-quote token overlap (does the evidence actually support the label?).

This doesn't require retraining any model. It's a JSON post-processing pass that could run in minutes and would immediately let downstream consumers filter for high-confidence, customer-driven signal vs. demo noise. The speaker separation alone reclassifies 34% of the current rows.
