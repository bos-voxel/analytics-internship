# Voxel Customer Call Analysis

## QnA

### 1. What non-safety or adjacent opportunities are actually showing up in these calls?

After grouping similar labels together and filtering out weak rows, three adjacent opportunities still show up clearly:

1. Reporting, boards, actions, and other workflow features that help customers use Voxel day to day.
2. Operations flow monitoring, especially doors, dwell time, congestion, and trailer turnaround.
3. Asset, shrink, liability, and security use cases.

The strongest signal is not a completely new computer vision category. It is the workflow around Voxel's existing detections: better reporting, follow-through, role-based views, and operational visibility.

### 2. How much should we trust the current extraction output?

We should trust it as a directional source of themes, but not as a clean frequency table without review.

There are 99 call files in the repo. Of those, 92 contain at least one extracted use case. In the non-safety bucket, there are 231 rows but 228 unique labels, which means the extractor is mostly inventing a new label each time instead of reusing a stable taxonomy. There are also 28 labels that appear in both safety and non-safety, 74 non-safety rows backed only by Voxel speakers, and 34 backed by just one quote.

So the output is useful for surfacing topics, but not reliable enough to prioritize product work directly from the raw rows.

## Cleaned view of the data

The strongest theme is not a brand-new computer vision use case. It is the workflow around the detections Voxel already has.

At a high level, the non-safety rows cluster into these groups:

- `Workflow / reporting / adoption`: 89 mentions across 44 calls
- `Asset / product / facility protection`: 42 mentions across 30 calls
- `Operations flow / efficiency`: 32 mentions across 22 calls
- `Admin / commercial / implementation noise`: 41 mentions across 22 calls

Those raw counts overstate demand, so I also used a stricter screen: keep only rows with customer voice, more than one evidence quote, no exact safety/non-safety overlap, and no obvious admin/commercial phrasing. Under that screen, the same themes still hold up:

- `Reporting / exports / rollups`: 15 calls
- `Actions / accountability workflow`: 9 calls
- `Boards / role-based views`: 9 calls
- `Flow / dwell / congestion / productivity`: 8 calls
- `Security / shrink / liability / investigations`: 6 calls

So the broad story does not change after cleanup. What changes is confidence.

![Raw vs trust-gated theme ranking](analysis/output/theme_raw_vs_trust_gated.png)

## Main quality issues

1. The labels are too fragmented. With 228 unique non-safety labels out of 231 rows, raw counting is misleading.

2. Safety and non-safety are not cleanly separated. 28 labels appear exactly in both buckets.

3. Too much of the signal is seller-led. 74 non-safety rows have only Voxel speakers in the evidence, which is weaker proof of customer demand.

4. Some rows are thinly supported. 34 non-safety rows have only one evidence quote.

5. Some rows are not real product opportunities at all. 41 look like admin, commercial, implementation, or planning noise rather than customer demand.

My takeaway is simple: use the extraction to surface topics, but do not use the raw output directly for prioritization.

![Trust funnel for non-safety rows](analysis/output/trust_funnel.png)

## Top 3 opportunities

### 1. Reporting, boards, and accountability around detections

This is the broadest adjacent signal in the data. Customers repeatedly ask for exports, rollups, reminders, due dates, role-based views, and ways to make follow-through visible.

Examples:

- In `Ember Transit Logistics / Voxel Monthly`, the customer likes being able to see who has been using the platform and wants help driving adoption.
- In `Signal Grid Works / Voxel Bi-Weekly Sync`, supervisors prefer Voxel boards over another tool because they are easier to understand.
- In `Voxel / South Track Dynamics Connect`, the customer asks for subscriptions, exports, date ranges, and reminders for overdue work.

Why it matters: this is how Voxel becomes part of the customer’s operating rhythm instead of just a place where clips appear.

### 2. Operations flow monitoring

This is the cleanest adjacent use-case family. The asks are concrete and fairly consistent: open-door duration, PIT dwell time, trailer turnaround, aisle congestion, and conveyor backups.

Examples:

- In `Kodiak Point Fabrication + Voxel - Deployment`, the customer explicitly connects parking duration and dwell time to operational flow.
- In `Voxel Grit Stack Operations sync`, trailer detention and turnaround time are described as a critical metric.
- In `Voxel - Cobalt Ridge Fabrication`, the customer asks about box backups on conveyors and door-open duration for turn-time management.

Why it matters: this looks like the easiest adjacent package for Voxel to sell because it is close to what the product already does.

### 3. Asset, shrink, liability, and security protection

This theme is smaller, but when it appears it is often tied to clear business value: loss, damage, liability, or unauthorized access.

Examples:

- In `Voxel Legacy Drive Fabrication`, the customer wants alerts on high-shrink items and says the right footage can save a large amount of money on incidents.
- In `Ridge Peak Manufacturing // Voxel Ai`, the customer asks for real-time alerts on unauthorized building access.
- In `Mason Line Supply / Voxel introduction`, yard-gate behavior is framed as a damage and carrier-compliance issue.

Why it matters: this is a credible path into loss prevention, facilities, and risk stakeholders.

## One practical improvement

I would add a simple review layer right after extraction.

For each extracted row, store 4 fields:

- whether any customer appears in the evidence
- whether the same label appears in the safety bucket
- whether the row has only one quote
- whether it looks like admin or commercial noise

Then only auto-aggregate rows that pass those checks, and send the rest to quick human review.

That would make the output much more useful without needing a full retrain of the extraction system.
