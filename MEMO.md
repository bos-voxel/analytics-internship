# Memo: Non-Safety Opportunities In Customer Calls

## Executive Summary

I reviewed 99 anonymized customer-call JSON files and normalized 702 extracted use cases: 471 safety use cases and 231 non-safety use cases. One thing I changed my mind on while reviewing the data: I do not think the best opportunities are totally separate from safety. The strongest signals were workflow and operations layers around the existing product.

My top three recommendations are:

1. Reporting, analytics, and leadership visibility
2. Action management, accountability, and follow-up workflow
3. Door, dock, yard, and operational-flow monitoring

I would treat the extraction output as useful for finding themes, but not reliable enough to use without review. In a manual review of 67 flagged quality-issue rows, I kept 13 as real opportunity signal, downgraded 38, and excluded 16. The biggest issue was evidence coming only from Voxel speakers rather than customers.

## Method

I flattened each JSON file into a use-case-level table with meeting metadata, safety/non-safety bucket, original label, description, evidence quotes, speaker counts, normalized category, confidence, and quality flags. I then grouped noisy labels into a smaller taxonomy: reporting/analytics/visibility, workflow/action management, door/dock/yard operations, asset/equipment/property damage, security/loss prevention, insurance/compliance/claims, productivity/throughput, and unclear/needs review.

I also reviewed representative quality issues. I fully reviewed the smaller flagged groups, including admin/commercial chatter and safety-adjacent misclassifications, then sampled larger groups such as platform-feature rows, Voxel-only evidence, and unclear rows. I labeled reviewed rows as Keep, Downgrade, or Exclude.

I ranked opportunities using three checks: frequency, customer-supported evidence, and whether the use case felt actionable for Voxel. I did not rank an area highly just because it had many labels; I discounted categories when the evidence was mostly Voxel-led or too generic.

A few things I deliberately did not treat as strong opportunity signal: Voxel-only demo language, rollout or contract discussion, safety use cases relabeled as non-safety, and broad productivity claims without a concrete operational behavior attached.

## Top Opportunities

### 1. Reporting, Analytics, And Leadership Visibility

This was the largest normalized non-safety category: 74 non-safety use cases, including 47 with at least one customer quote. The strongest signals were specific reporting workflows, not just generic dashboard mentions.

Examples:

- A customer asked whether Voxel could work with their external incident-management system and feed their reporting layer automatically.
- A customer wanted custom date ranges for a weekly dashboard used with regional leadership.
- A customer described using monthly reports and data exports in their own shift-level tracking.
- A customer wanted per-camera heatmap drill-downs by incident type, rather than only seeing generic dates.

Recommendation: Voxel should pay attention to reporting and analytics as a product-layer expansion. This likely means better exports, reporting subscriptions, dashboard customization, heatmap drill-downs, and integrations into systems customers already use for incident management and leadership reporting.

Confidence: High. This opportunity appears frequently and has multiple customer-supported examples. The caveat is that some extracted rows are platform-feature requests rather than separate non-safety markets.

### 2. Action Management, Accountability, And Follow-Up Workflow

This was the second-largest normalized non-safety category: 42 non-safety use cases, including 25 with at least one customer quote. The pattern is that customers do not only want detections; they need a workflow for turning detections into follow-up, coaching, assignments, and documentation.

Examples:

- A customer asked how to find completed and in-progress actions after a workflow change.
- A customer described needing leaders to review Voxel-provided video with employees in a controlled setting.
- A customer asked what happens when a supervisor rejects an assigned action.
- A customer asked about auto-triggered follow-ups and digests so leaders do not have to sit behind a computer all day.

Recommendation: Voxel should treat action management as a safety-adjacent workflow opportunity. The product value is not only detecting risk, but helping teams close the loop through ownership, due dates, reassignment, digests, and traceable follow-up.

Confidence: Medium-high. The customer pain is real, but this category should be interpreted carefully because many action-management rows were Voxel-led demo language. Customer-supported examples should get more weight than raw frequency.

### 3. Door, Dock, Yard, And Operational-Flow Monitoring

This category had 26 non-safety use cases, including 16 with at least one customer quote. It is smaller than reporting or action management, but it is the cleanest operational opportunity: open dock doors, PIT parking duration, idle time, yard gate behavior, congestion, aisle obstruction, and pallet buildup.

Examples:

- A customer asked about door-open monitoring and explained that some doors need to stay open longer during freight work, which suggests threshold tuning matters.
- A customer explained that PIT parking-duration events were driven by vehicles being parked during lunch or in specific zones.
- A customer discussed logging yard gate driver behavior so trucking companies could be notified when drivers violate site rules.
- A customer described dry dock congestion and running numbers on splitting shifts to reduce pallet buildup.

Recommendation: Voxel should explore this as an operations-monitoring extension using the same primitives it already has: camera zones, duration thresholds, alerts, trend reporting, and review workflows. This is more concrete than generic productivity and less speculative than some security/loss-prevention examples.

Confidence: Medium. The signal is credible, but the use cases are operationally varied and would need tighter scoping before becoming a product roadmap item.

The hardest call was whether to include security/loss prevention or asset/equipment/property damage in the top three. I left them out because the individual examples were interesting but more fragmented. Door/dock/yard monitoring felt more actionable because the examples shared a common operating pattern: zones, thresholds, duration, and follow-up.

## Extraction Quality Issues

The extraction output is helpful for finding themes, but I would not trust the labels directly. The biggest issues I found were:

- Voxel-only evidence: 275 flagged rows had evidence only from Voxel speakers. These may reflect pitch/demo language rather than customer demand.
- Platform features labeled as use cases: 84 rows looked like dashboards, workflows, analytics, or reporting features rather than distinct customer opportunities.
- Safety-adjacent or misclassified non-safety rows: some non-safety rows were really safety analytics, no-pedestrian-zone tuning, forklift compliance, or safety coaching workflows.
- Admin/commercial chatter: 19 rows looked more like pilots, rollouts, contracts, vendor evaluation, or implementation planning than product use cases.
- Overstated labels: some labels made a stronger claim than the evidence supported, especially where the evidence was vague or Voxel-led.

This does not make the extraction useless. It is useful as a first-pass clustering tool, but it needs a review layer before it is used for product or go-to-market decisions.

## Suggested Workflow Improvement

I would add a lightweight evidence-quality rubric before using extracted use cases for product or GTM decisions. Each extracted use case should be tagged with two additional fields:

- Evidence source: customer-stated, Voxel-suggested, inferred, or unclear
- Review decision: keep, downgrade, exclude, or needs manual review

The most important change is to separate customer demand from Voxel-led demo language. In this dataset, the largest quality issue was Voxel-only evidence. I would not automatically delete these rows, because some may still describe plausible opportunities, but I would prevent them from being counted as strong customer signal unless a reviewer confirms them.

A practical review queue should prioritize:

- non-safety rows with zero customer quotes
- non-safety rows containing safety terms such as PPE, injury, no-pedestrian zone, forklift, or coaching
- rows labeled as dashboards, reporting, workflows, or analytics where the evidence may only describe a platform feature
- rows involving pilots, contracts, rollouts, vendor comparisons, or implementation planning

I would test the rubric on a small sample of flagged rows and compare whether the top opportunity rankings change after review. If the rankings are stable, the automated taxonomy is probably good enough for directional analysis. If the rankings change materially, Voxel should rely on the reviewed subset rather than the raw extraction counts.
