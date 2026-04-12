# Non-Safety Opportunities in Voxel Customer Calls

## Starting Point

- 99 call transcripts, 89 usable (7 empty, 3 off-topic)
- 692 use cases extracted (471 safety, 221 nonsafety)
- 649 unique labels across 692 rows, so I grouped them into 25 categories to make the data countable

## Top 3 Non-Safety Opportunities

| Opportunity | Calls | Evidence | Customer Voices | Confidence |
|-------------|-------|----------|-----------------|------------|
| Analytics & Reporting | 21 | 83 | 25 | HIGH |
| Operational Efficiency | 17 | 53 | 17 | HIGH |
| Dock & Door Operations | 13 | 30 | 7 | HIGH |

**Analytics & Reporting** is the strongest signal. Customers are asking for heatmaps, trend analysis, benchmarking, and leaderboards. Some are already using Voxel Boards and want more.

> "I know I can go into the dashboard today and see a heat map on overreaches in a certain area and say there's a hot spot."

**Operational Efficiency** shows customers extending safety cameras into operations. They want forklift idle time tracking, parking duration monitoring, and conveyor anomaly detection.

> "They can identify where different rollers are behaving a bit differently than expected. Early detection for downtime events."

**Dock & Door Operations** covers door duration monitoring, trailer detection, and dock congestion. It sits at the safety/operations border, making it a natural expansion since cameras are already pointed at docks.

## Extraction Quality

56% of rows had at least one quality issue.

| Issue | Count | What it means |
|-------|-------|---------------|
| Voxel-only speakers | 228 | No customer voice, could be sales pitch |
| Admin noise | 191 | "Schedule follow-up" extracted as a use case |
| Weak evidence | 71 | Single quote, no customer speaker |
| Cross-bucket | 56 | Same label in both safety and nonsafety |

The pipeline finds real topics but over-extracts. It treats meeting logistics the same as product requests, and can't tell who brought up a topic.

## Suggested Fix

Add a post-extraction filter: drop use cases with zero customer quotes, exclude admin keywords (action item, follow-up, training recap), and merge near-identical labels within the same call. This could cut ~30% of noise without touching the extraction LLM.
