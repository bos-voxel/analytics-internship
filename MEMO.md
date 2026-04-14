# Voxel use case extraction — non-safety opportunities and data quality

**Dataset:** 99 call JSONs in `safety-nonsafety/`, 702 extracted use cases (471 safety, 231 nonsafety). 92 of 99 calls have at least one use case; 7 are empty in both buckets.

## TL;DR
Three non-safety opportunities are worth attention: door/dock duration monitoring, operational flow detection, and the platform/data-plumbing cluster (boards, exports, integrations). I'd be cautious trusting the extraction at the label level — 94% of labels are singletons, ~25 calls have the same use case in both safety and nonsafety buckets, and the extractor regularly fires on Voxel-side talk and even on customer requests Voxel declined. The single highest-leverage fix is adding a stance/source field to extraction, not a better taxonomy.

## Top 3 non-safety opportunities

**1. Door / dock / trailer duration monitoring.** At least 13 distinct calls, with the same underlying detector ("is door/dock state X for longer than Y") serving three buyer personas: refrigeration energy savings, dock turn time, and after-hours security. Labels include "Open dock door duration monitoring and threshold tuning" (8 evidence quotes), "Cold storage door monitoring for energy savings", "Open cooler/freezer door monitoring for energy/product protection", "Trailer detention and turnaround time tracking", "Trailer pull-away detection at docks", "After-hours dock door open alert (lights off)". This is the cleanest cross-sell story in the dataset — Voxel already does trailer pull-away detection on the safety side, so most of the model work is sunk cost.

**2. Operational flow detection.** 18 distinct calls touch congestion, conveyor jams, aisle/pallet flow, parking dwell, idling, or bottlenecks. Examples: "Conveyor jam/no-obstruction detection and root-cause review" (4 quotes, repeated across calls), "Aisle obstruction and pallet buildup monitoring to improve pallet flow" (3), "PIT parking duration and dwell-time analytics for operational flow" (2), "Conveyor congestion detection for operational efficiency" (3). The buyer here is Operations rather than EHS — different sales motion, but the cameras are already installed and the underlying detectors substantially overlap with PIT/forklift work.

**3. Data plumbing — boards, role-based access, exports, integrations.** This is the most common nonsafety cluster by call count: ~15 calls touch API/BI integration, 12 ask for role-based boards and dashboards, 10 want scheduled email reports. Examples: "API and BI integration for leading/lagging metrics" (3 quotes), "Email summaries for insight without platform login" (2), "Report subscriptions and exports (PDF/CSV/PPT) for stakeholder sharing" (3), "Use Voxel videos in training and explore LMS (Cornerstone) integration" (3). Strictly this is a customer-success blocker more than a product opportunity, but it shows up in roughly a third of all calls and the requests are concrete and consistent. Worth a workstream regardless of where it lands organizationally.

I deliberately did **not** put shrink/damage in the top 3 even though it has more total mentions, because it's already on the safety roadmap (rack impact, PIT collisions). Honourable mention: **food hygiene / controlled-environment compliance** — only 5 calls, but it's the only theme that points at a new vertical (food processing) rather than a new feature for the current one.

## How much should we trust the extraction?

Not very much at the label or bucket level. The evidence quotes themselves are mostly fine; the labels and bucket assignments are unreliable. Specific issues, ordered by how much they distort the picture:

**Free-text labels masquerading as a taxonomy.** 702 use cases produce **658 unique normalized label strings; 94% are singletons.** The most-frequent label ("PPE compliance monitoring") only appears 8 times. You cannot `value_counts()` this and learn anything. Any aggregation needs manual or semantic clustering. If anything is being sliced by raw label today, the slice is wrong.

**Bucket leakage, including same-call double-counts.** 28 labels appear in both safety and nonsafety buckets across the dataset; ~25 calls have the same label in both buckets *within the same call*. Cleanest example: `eca035c7-1e29-4bfc-adbf-ae4c7937c9dc.json` (Forge Axis Solutions) contains "Assign incidents and track accountability" in *both* buckets, with **identical evidence quotes**. The descriptions differ only by inserting the word "safety" once. Separately, 19 labels in the nonsafety bucket literally contain the word "safety" (e.g. "Safety performance analytics, gamification, and automated reporting"). The bucket assignment is unreliable in both directions.

**Extraction fires on things that aren't customer use cases.** Three flavors I verified by reading:

- *Voxel-side talk treated as customer signal.* File `1ffac178-0eee-4534-8fac-8babb3831770.json` produces two confident-looking nonsafety use cases — "Hot desk booking and seat allocation" (9 evidence quotes) and "Attendance visibility and office usage analytics" (9 quotes). Both are entirely sourced from a Voxel employee (`@voxelai.com` domain) talking about Voxel's own internal office space, while the customer is pitching their own SaaS product back to Voxel and explicitly says "I don't think so" when asked if anyone needs it. **These use cases have more evidence than most real ones — quote count is not a quality signal.**
- *Customer requests Voxel declined.* "Fatigue monitoring inquiry (**not supported by Voxel**)", "Identity resolution for incident investigations (**facial recognition request**)" — both labels self-identify as out of scope and were extracted anyway.
- *Single-quote labels that contradict the quote.* Cedar Brook Foods training call (`01c88a52-b251-43eb-bdd9-51c94643c04e.json`) produces "Video footage retrieval" from one quote in which the customer literally says: "I do **a little bit** of footage retrieval, but **for the most part, more so technical manager** of the system." The label asserts; the evidence retracts.

**Customer-specific proper nouns leaking into labels.** Several labels treat an internal site/area name as if it were an abstracted product use case: "Reduce **Chipotle** dry dock congestion by splitting shifts" (Chipotle is the name of a dock area inside a Bridge Mill Transport facility, not the burrito chain), "Track and find completed/in-progress actions across **Wilmington**", "Change impact markers after lowering rack at **Headliners**". These never aggregate with anything else and shouldn't be product signal.

**Empty calls.** 7 of 99 files have zero use cases in either bucket. Could be dead transcripts, pure scoping calls, or pipeline failures — worth a check.

## Workflow improvement: add a stance dimension

The change I'd prioritize is not a tighter taxonomy. It's adding a **stance** field on every extracted use case, with values like `confirmed_in_use`, `desired_future`, `requested_unsupported`, `proposed_by_voxel`, and `incidental_mention`. Most of the noise above collapses into the last two categories. A flat "is this a use case y/n" prompt cannot distinguish "the customer uses Voxel for X" from "Voxel demoed X" from "the customer's own product does X" from "the customer asked and Voxel said no".

If you want a smaller change before doing that: record the **speaker email domain** on every evidence quote, then drop any use case where 100% of quotes come from a Voxel employee. That single rule would have killed the hot-desk extraction entirely. I've added speaker domains to my flat dataset for exactly this reason — it took ~5 lines of Python and would catch the largest single failure mode I found.

## Assumptions and limits
- Concept counts are regex over label+description, not embeddings. Probably ±20%.
- "Calls" is the more honest unit than "use case rows" because the extractor double-counts; I report calls wherever possible.
- I did not deduplicate customers across recurring syncs. Some themes are inflated by repeat customers.
- I read ~10 calls in detail and skimmed the rest via the dumped CSVs. The pattern claims above are based on instances I personally verified, not on aggregate text matching.
- I worked from the post-extraction JSON only, not original transcripts.
