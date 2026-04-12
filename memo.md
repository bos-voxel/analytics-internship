# Non-Safety Opportunity Analysis: Findings and Recommendations

**To:** Voxel product and GTM teams  
**From:** [Analyst]  
**Date:** April 2026  
**Re:** What non-safety opportunities are showing up in customer calls, and how much should we trust the extraction output?

---

## 1. Dataset and approach

I analyzed all 99 anonymized customer call files in the `safety-nonsafety/` folder. The extraction pipeline produced 702 total use case labels: 471 in the safety bucket and 231 in the non-safety bucket. 20 files had zero non-safety extractions. The non-safety labels are the focus of this memo.

Because almost every non-safety label is unique (228 unique labels out of 231 rows), I normalized them into a small set of practical categories using keyword-based rules. This is a rough pass, not a final taxonomy. The notebook has the full logic and examples.

---

## 2. Quality issues in the extraction output

The extraction pipeline is useful as a first pass for surfacing what topics come up in calls. It is not reliable enough to use directly for aggregation, prioritization, or product decisions. Here is why.

**Near-zero label reuse.** The pipeline generates a new free-text label for almost every use case it finds. Out of 231 non-safety rows, 228 have a unique label. This makes it impossible to count themes or compare across calls without doing normalization work after the fact. For example, "open dock door duration monitoring," "dock door open-duration tracking," and "operational analytics: monitor open door durations" all mean the same thing but are three separate labels.

**Leaky safety/non-safety boundary.** 28 labels appear in both the safety and non-safety buckets within the same file — the exact same text in both lists. Beyond exact duplicates, 54 of the 231 non-safety labels (23%) contain safety keywords like "incident," "obstruction," "PIT," "hazard," or "safety." Some of these are legitimately non-safety angles on safety topics (like cost savings from fewer incidents), but many look like they simply ended up in the wrong bucket. This is a meaningful classification problem.

**Low-evidence extractions.** 34 non-safety labels (15%) are backed by only a single quote or no quotes at all. These are low-confidence extractions where the pipeline may have inferred a use case from a passing mention. For instance, "IoT devices for the general supply chain" has one vague quote and does not represent a concrete opportunity. "Potential expansion to retail stores" is backed by one quote that is more speculation than demand.

**Generic admin items.** Some extracted labels are not product use cases at all — they are account management or commercial items like "contract renewal language clarification," "ongoing partnership and customer success support," or "getting sites onto the same schedule." These add noise to any attempt to understand product demand.

---

## 3. Cleaned and normalized view of the non-safety opportunity set

After normalization, the 231 non-safety labels group into these categories:

| Theme | Count | % | What it covers |
|---|---|---|---|
| Operational monitoring | ~73 | 32% | Dock door timing, trailer turnaround, after-hours presence detection, parking/idle duration, congestion, heatmaps, open cooler/freezer doors, equipment condition |
| Reporting and exports | ~46 | 20% | Cross-site dashboards, BI integration, PDF/CSV/PPT exports, executive summaries, shift-level analytics, year-over-year comparisons |
| Workflow and action management | ~32 | 14% | Corrective action assignment, coaching loops, follow-up tracking, accountability reporting, role-based access |
| Platform and product workflow | ~18 | 8% | Integration with existing cameras/VMS, notification delivery, video/clip tools, boards, privacy blurring, localization |
| Labor and time savings | ~15 | 6% | Reducing manual observation time, automated alerts replacing floor walks, staff efficiency |
| Business value and ROI | ~11 | 5% | Insurance premium reduction, claims data, shrink/loss prevention, property damage costs |
| Engagement and adoption | ~10 | 4% | Gamification, leaderboards, training content, supervisor adoption |
| Commercial and account management | ~8 | 3% | Pilot planning, vendor evaluation, contract updates, stakeholder alignment |
| Compliance and regulatory | ~5 | 2% | Food safety PPE, regulatory monitoring, OSHA-adjacent |
| Security monitoring | ~5 | 2% | License plate recognition, perimeter intrusion, restricted access, facial recognition |
| Quality and inventory monitoring | ~5 | 2% | Product condition monitoring, quality inspection |
| Other | ~3 | 1% | Miscellaneous items that don't fit cleanly |

The exact counts depend on how you draw the keyword boundaries. These are approximate but directionally stable — I checked edge cases and the top three themes hold up regardless of how you handle the borderline labels.

---

## 4. Top 3 non-safety or adjacent opportunities

### Opportunity 1: Operational monitoring beyond safety

This is the largest cluster by a wide margin. Customers are asking Voxel to monitor things that are not safety hazards but are operationally important: how long dock doors stay open, how long trailers sit at docks, whether people are in facilities after hours, how long equipment sits idle, and where congestion builds up.

**Evidence strength:** High. These labels appear across many different customer calls and industries (distribution, retail, manufacturing). They are backed by specific, concrete quotes — customers describing actual operational pain points, not just abstract interest. Examples include trailer detention time tracking, cold storage door monitoring for energy savings, and after-hours dock door alerts.

**Why it matters:** This is the most natural adjacent product move. Voxel already has cameras, zone detection, and dwell-time logic deployed for safety. Many of these operational monitoring use cases are technically close to what the platform already does. The demand is broad enough across customers that it is probably not one-off noise.

### Opportunity 2: Reporting, exports, and cross-site analytics

Customers want to get data out of the Voxel platform and into their existing workflows. They ask for PDF and CSV exports, integration with BI tools, executive dashboards that span multiple sites, shift-level reporting, and the ability to share summary views with leadership who do not log into the platform.

**Evidence strength:** High. This shows up in both explicit feature requests ("export data to external BI/EHS systems") and in descriptions of how customers currently use the platform ("weekly trend reporting and executive/corporate views"). It appears across large multi-site accounts and smaller ones.

**Why it matters:** This is less about a new product and more about making the existing product stickier and more useful to people beyond the safety manager. If leadership can get a weekly email summary without logging in, the platform becomes embedded in the organization's reporting rhythm. This is a retention and expansion play.

### Opportunity 3: Workflow and action management

Customers want to assign follow-up actions when an incident is flagged, track whether those actions get completed, hold specific people accountable, and close the loop with coaching. Several calls describe wanting the platform to be where corrective actions live — not just where detections happen.

**Evidence strength:** Moderate to high. This theme appears across ~32 labels in many files, though some of the labels are vague ("actions workflow for incident and task management" could mean a lot of things). The concrete quotes are about specific needs: assigning incidents to supervisors, tracking overdue actions, and tying coaching sessions to specific video clips.

**Why it matters:** This is the gap between "detection" and "outcome." Right now Voxel finds things; customers want it to also help them do something about those things. Building out the actions workflow is a way to increase daily usage and make the platform harder to replace.

---

## 5. Practical improvement to the extraction workflow

**Add a constrained label set to the extraction prompt.**

The biggest practical problem with the current extraction output is that labels are generated as free text. This means:
- You cannot aggregate across calls without post-hoc normalization
- Semantically identical use cases get different labels every time
- It is hard to tell whether a label is a real product use case or an account management note

A straightforward fix is to give the extraction pipeline a short reference list of 15-20 canonical non-safety themes (like the ones in section 3 above) and ask it to map each extraction to the closest theme while still outputting the free-text description. This gives you the best of both: a structured field you can aggregate on, plus the detail of the raw description.

This would not require a perfect taxonomy up front. Even a rough list would eliminate the problem where "open dock door duration monitoring" and "dock door open-duration tracking" are treated as different things. You could refine the list over time as you see what the pipeline actually produces.

A secondary improvement would be to add a confidence flag based on evidence count. Labels backed by a single ambiguous quote should be marked as low-confidence so reviewers can focus their time on the higher-quality extractions first.

---

## 6. Final recommendation

The extraction output is directionally useful. It does pick up real themes from customer conversations, and those themes are consistent enough across calls to be meaningful once you normalize them. But it needs a layer of structure and review before it can inform product or GTM decisions.

The three strongest non-safety signals — operational monitoring, reporting/exports, and action management workflow — are worth investigating further. They show up repeatedly, they are backed by concrete customer quotes, and they are technically adjacent to what Voxel already does. The operational monitoring cluster in particular is large enough and specific enough that it looks like genuine demand rather than noise.

I would not treat the other categories (security monitoring, quality inspection, compliance) as strong signals yet. They appear in only a few files each, often with thin evidence, and may reflect one-off customer conversations rather than broad demand.
