# Voxel Non-Safety Opportunity Analysis
**Author:** Mitali Purwar  
**Dataset:** 99 anonymized customer call extractions  

---

## 1. What the Data Contains

The extraction pipeline produced 702 use cases across 99 calls: 471 safety and 231 non-safety. 

---

## 2. Extraction Quality: What to Trust and What Not To

**Label fragmentation is the dominant problem.** 228 of 231 non-safety labels are unique (98.7% unique rate). The extractor generates free-form labels from scratch on every call rather than mapping to a fixed vocabulary. This means naive frequency counts are almost meaningless since the same concept appears as four different labels across four calls, each counting as 1 instead of 4. The real frequency of any theme is significantly undercounted without manual clustering.

**24% of calls have the same label in both buckets simultaneously.** In 24 of 99 calls, an identical label string appears in both `safety_use_cases` and `nonsafety_use_cases`. Examples: "Track and close the loop on safety corrective actions with the Actions workflow," "Enterprise safety analytics and summary view," "Ergonomics detection and real-time coaching." The extractor is not resolving the classification but is placing items in both buckets and leaving the contradiction unresolved.

**26 non-safety items contain clear safety-core language in their label.** Using word-boundary matching on the label alone (not descriptions, to avoid false positives from buried keywords), the check identified items like "Safety incident reporting and trend analysis," "Assign and track safety actions with role-based access," and "Continuous AI safety coverage vs human observation" sitting in the non-safety bucket. These are strong candidates for misbucketed safety items rather than true adjacent opportunities.

**9 items are admin or vendor-relationship chatter, not product use cases.** "Contract renewal language clarification," "Timing follow-up around internal planning," "Cost-sensitive vendor evaluation," and "Responsive customer support and troubleshooting" are CSM housekeeping notes. The extractor treated anything discussed in a call as a use case, regardless of whether it reflects something Voxel could build toward.

**45 non-safety use cases are supported by very short evidence quotes** (under 35 characters). Quotes like "We're going to do a pilot," "We can track that progress," and "Second is our heat mapping tool" do not credibly establish customer intent for a specific capability. The pipeline is completing its schema rather than withholding low-confidence extractions.

**7 calls returned zero use cases in both buckets.** These are likely genuine low-content calls (intro calls, brief syncs), but the pipeline flags them silently rather than explicitly.

**Overall trust level: moderate to low without post-processing.** The raw output is noisy enough that no single label or count should be taken at face value. The signal is real but requires normalization before it can inform product or GTM decisions.

---

## 3. Cleaned View: Theme Taxonomy

Because the label space is so fragmented, theme counts by distinct calls are the only reliable signal. A call is counted once per theme regardless of how many labels it generated for that theme, which corrects for both label proliferation and within-call redundancy.

| Theme | Distinct Calls | Share of All Calls |
|---|---|---|
| Workflow & Action Management | 37 | 37% |
| Reporting & Multi-Site Analytics | 35 | 35% |
| Other / Noise | 31 | 31% |
| Operational Monitoring | 27 | 27% |
| Video & Investigation Support | 13 | 13% |
| Security & Loss Prevention | 9 | 9% |
| Adoption / Change Management | 8 | 8% |
| Integration & Technical Infra | 7 | 7% |
| Quality / Damage / Condition | 4 | 4% |

The 31% "Other / Noise" figure is itself informative — it means roughly a third of calls are generating non-safety labels that don't map cleanly to any coherent product opportunity, which reinforces the quality concerns above.

---

## 4. Top 3 Non-Safety / Adjacent Opportunities

### 1. Workflow & Action Management — 37 distinct calls (37%)

Workflow and action management is the most consistently discussed non-safety theme in the dataset. Customers want a complete execution layer: single-owner assignment, due dates, role-based visibility, automated reminders for overdue items, completion tracking, and coaching loops tied directly to incident clips. Several calls describe the current state as confusing or incomplete and supervisors don't know how to navigate it, and customers want it finished.

Evidence from the transcripts:

> *"I'm going to say Connor's the owner of this assignment or this action."*  
> *"I really need Derek and David to have visibility into this too."*  
> *"There seems to be some confusion amongst the supervisors about how they navigate it now."*

**Implication:** Voxel is being used as an execution layer, not just a detection system. Customers want to close the loop from alert to corrective action inside the platform. If Voxel doesn't own the full loop from alert to action, customers will close it in another tool.

---

### 2. Reporting & Multi-Site Analytics — 35 distinct calls (35%)

Customers with multiple sites want things the platform does not fully deliver today: custom date ranges, executive roll-up views across facilities, exportable reports (PDF, CSV, PPT), automated weekly digests, and year-over-year trending. The need for data storytelling and decision support comes up repeatedly as these customers need to present Voxel's output to leadership, not just use it themselves.

Evidence from the transcripts:

> *"We have a summary view where all those sites feed into one."*  
> *"Enterprise visibility into how often, when, and where those things are happening."*  
> *"A lot of what we do is help customers have that internal conversation when spending is under more scrutiny."*

**Implication:** Customers need data storytelling and decision support tools, not just real-time alerts. This is a platform depth opportunity, not a new product. These customers are already using Voxel for safety and want richer access to what they already have.

---

### 3. Operational Monitoring — 27 distinct calls (27%)

Customers are actively asking to use their existing Voxel cameras for non-safety operational monitoring: open door duration (dock doors, cold storage, after-hours), parking duration and dwell-time tracking for PITs and trailers, aisle congestion and pallet flow, and conveyor management. The motivations span energy cost, throughput, and turn-time, none of which are about injury prevention.

Evidence from the transcripts:

> *"If you're parked in this area for more than 10 seconds, then give me an incident."*  
> *"Anything around parking duration to see how long they're on the charger?"*  
> *"Within a camera view, what are the hot spots where this is occurring within?"*

**Implication:** Voxel is naturally expanding into operations and efficiency use cases. This is the most technically natural adjacent move as it reuses the same hardware and detection infrastructure but sells outcomes to operations managers rather than EHS teams, widening the buyer persona.

---

## 5. One Practical Improvement to the Extraction Workflow

**Introduce a controlled taxonomy with a human review layer.**

The single highest-leverage change is to give the extraction pipeline a fixed list of ~25 to 30 canonical use case labels and require the model to map each extraction to the closest one (with an explicit "Other — describe" fallback). This would:

- Reduce the 98.7% unique-label rate to a manageable taxonomy, making cross-call frequency counting reliable without manual clustering
- Force an explicit classification decision at extraction time, surfacing ambiguous items in the "Other" bucket for human review rather than hiding them in unique labels
- Make the safety vs. non-safety boundary explicit per canonical label, which would likely reduce the 24% cross-bucket duplication rate
- Enable a lightweight review step where a human flags cross-bucket conflicts, weak-evidence items, and admin noise before results are used downstream

The theme clusters identified here are a reasonable bootstrap vocabulary. The cost of implementing this is low and the cost of not doing it is that every downstream analysis requires the same manual clustering work done here.
