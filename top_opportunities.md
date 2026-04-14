# Top Non-Safety / Adjacent Opportunities

Based on `normalized_use_cases.csv` and the sampled human review in `quality_issues.csv`, I would prioritize these three opportunity areas.

## 1. Reporting, Analytics, And Leadership Visibility

This is the largest non-safety category in the normalized data: 74 extracted non-safety use cases, 47 with at least one customer quote. It includes dashboards, exports, all-site views, heatmap drilldowns, KPI tracking, and integrations into existing reporting systems.

Evidence examples:
- A customer asked whether Voxel could work with their external incident-management system and feed their reporting layer automatically.
- A customer requested custom date ranges for a weekly dashboard used with regional leadership.
- A customer described using monthly reports/data exports in their own shift-level tracking.
- A customer wanted per-camera heatmap drill-downs by incident type, not just a generic date view.

Why it matters:
This is adjacent to Voxel's existing product and appears repeatedly across different customer contexts. The main caveat is that some rows are platform-feature requests rather than new markets, so I would frame this as an expansion of the analytics/reporting layer rather than a wholly separate product line.

Confidence: High.

## 2. Action Management, Accountability, And Follow-Up Workflow

This is the second-largest non-safety category: 42 extracted non-safety use cases, 25 with at least one customer quote. It includes assigning follow-ups, tracking completed/in-progress actions, rejected action workflows, automated digests, and accountability across supervisors/shifts.

Evidence examples:
- A customer asked how to find completed and in-progress actions after a workflow change.
- A customer described needing equal time blocked for leaders to address alerts and review Voxel-provided video with employees.
- A customer asked what happens when a supervisor rejects an assigned action.
- A customer asked about auto-triggering follow-ups and digests so leaders do not have to sit behind a computer all day.

Why it matters:
This is not a pure non-safety opportunity; it is a safety-adjacent workflow layer. But it is a credible customer pain point because teams need to turn detections into accountable action. The main caveat is that many action-management examples are Voxel-led demo language, so customer-supported examples should get more weight than raw count.

Confidence: Medium-high.

## 3. Door, Dock, Yard, And Operational Flow Monitoring

This category has 26 extracted non-safety use cases, 16 with at least one customer quote. It includes open dock door duration, PIT parking duration, fork-truck idle time, yard gate behavior, dock congestion, aisle obstruction, and pallet buildup.

Evidence examples:
- A customer asked about door-open monitoring and explained that some doors need to stay open longer during freight work, suggesting threshold tuning matters.
- A customer explained PIT parking duration issues caused by vehicles being parked during lunch or in specific zones.
- A customer discussed logging yard gate driver behavior so trucking companies could be notified when drivers violate site rules.
- A customer described dry dock congestion and running numbers on splitting shifts to reduce pallet buildup.

Why it matters:
This is the cleanest "non-safety operations" opportunity among the top candidates. It is more concrete than generic productivity and less speculative than security/loss prevention. It may also reuse existing video zones, duration thresholds, and alerting workflows.

Confidence: Medium.

## Honorable Mentions

Security / loss prevention had some strong individual examples, including shrink alerts in high-risk aisles and unauthorized access detection, but the category was smaller and sometimes overlapped with no-pedestrian-zone safety logic.

Asset / equipment / property damage also had promising examples, including product condition monitoring, downtime prevention, and rack/product impact detection, but the evidence is more heterogeneous and may need a separate segmentation pass before ranking it above door/dock/yard operations.
