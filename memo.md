# What Voxel's Customer Calls Say About Non-Safety Opportunities

**Lavanya Nallani | April 2026**

---

## The short answer

There are three legitimate non-safety opportunities in this dataset worth taking seriously.
The extraction pipeline that surfaced them has a real mechanical flaw that inflates the numbers
and reduces credibility. Both things are fixable.

---

## How much to trust the extraction

Less than face value, for a specific reason. After reading the files directly, I found multiple
calls where the pipeline copied the same use case -- same label, same description, same evidence
quotes -- into both the safety and non-safety list simultaneously. This is not edge-case
ambiguity; it is a bug in how the two-bucket output gets constructed.

Four examples from files I read in full:

- **Copper Forge Industrial** (`e4b2f981`): "Quantify impact of safety interventions with
  leading indicators" and "Assign and track safety actions with role-based access" appear
  with every evidence quote identical in both lists.
- **Keystone Steel follow-up** (`62eb5dc9`): Four use cases are exact duplicates across both
  buckets, including "Gamify adoption," "Track intervention impact," and "Corrective actions."
- **Cobalt Plant Industrial** (`cc1e178e`): "Drone-based remote inspection and auditing" is
  word-for-word identical in both lists.
- **Blue Peak Services** (`aa7a4873`): "Area controls" duplicated verbatim.

Beyond the mechanical duplication, two other issues are worth flagging:

A notable share of evidence quotes come from Voxel employees delivering demos or coaching,
not from customers expressing a need. "Maybe it leads to an operational improvement" (Voxel
CSM, `aa7a4873`) is a prompt during a review call, not a customer request. The pipeline
does not distinguish the two.

A handful of use cases rest on a single quote of a few words, or on evidence too vague to
support the label. The clearest case: `a7293f69` labels a use case "Sensitive-inventory
monitoring pilot" while every quote says something like "We're going to do a pilot" -- no
inventory, no monitoring, no specifics.

**Bottom line:** the raw non-safety count is inflated, and some themes appear stronger than
they are because duplicates get counted twice. The analysis below works around this by tracking
distinct calls rather than total extraction count.

---

## Top 3 non-safety opportunities

### 1. Accountability and action workflow

Across the dataset, this came up more than anything else — and it has
the clearest customer voice behind it. Customers want Voxel to close the corrective-action
loop: assign incidents to a named supervisor, set a resolution deadline, track whether it was
handled. Several calls explicitly describe routing by severity -- coaching for lower-risk
events, HR documentation for higher ones.

Why this matters beyond safety: it converts Voxel from a passive alert feed into a management
system with accountability trails. Once Voxel owns that workflow, it is much harder to remove
at renewal. It also gives safety managers something concrete to show EHS leadership.

> "If I noticed I've got something that's constantly creating a pinch point with the forklifts,
> and I want those obstructions moved in the next several hours, and I assign it to an
> individual, and I can track it..." -- Keystone Steel (`62eb5dc9`)

> "Now we have actions where I'll give you a timeframe: you have till a week from today to
> finish it." -- Ember Transit Logistics (`031a0de2`)

---

### 2. Reporting, analytics, and data integration

More common in larger accounts and later-stage deployments. Customers want Voxel data in the
systems they already use -- incident management platforms, BI layers, EHS reporting tools --
so leadership does not need a separate Voxel login. Specific patterns named across multiple
calls: API feeds into reporting layers, automatic event creation in incident management systems,
cross-facility rollup dashboards, daily automated digests, and integration of Voxel's leading
indicators with lagging data like workers comp claims.

The adjacent opportunity here is ROI quantification: a few calls show customers working out
whether Voxel pays for itself by preventing claims. That math requires combining Voxel's data
with external cost data, which today requires a manual exercise.

> "If you have data that could feed directly into our reporting layer to give us heat maps...
> then leadership would not need to log into Voxel directly." -- Ridge Stack Industrial
> (`4a8eec15`)

> "Possibly having APIs from both systems and using a reporting layer that lets you see
> proactive, leading, and lagging indicators together." -- Cobalt Ridge Fabrication (`512af163`)

> "An average work comp claim is REDACTED... two and a half to a few injuries avoided will pay
> for itself." -- Keystone Steel (`62eb5dc9`)

---

### 3. Operational intelligence

A smaller theme, but with a different kind of buyer — concentrated in larger logistics and 3PL accounts.
The premise is that the cameras already installed for safety can also flag operational problems:
conveyor pile-ups that slow throughput, dock door duration as a proxy for trailer turn-time,
movement patterns and bottlenecks during peak shifts.

What makes this strategically interesting is the buyer. The person who cares about conveyor
throughput and dock turn-time is an operations or supply chain leader, not a safety manager.
That is a different budget, a different conversation, and an expansion path that safety-framed
pitches cannot access. One specific subfeature -- open door duration tracking -- came up
unprompted in at least two separate calls as an operational metric customers wanted.

> "To sum that up, there is definitely an operational-efficiency opportunity in addition to the
> safety piece if material starts to pile up." -- Cobalt Ridge Fabrication (`512af163`)

> "The turn time, like trailer load and unload, that's something we're tackling operationally
> as well." -- Cobalt Ridge Fabrication (`512af163`)

---

## One practical improvement

Fix the cross-bucket duplication first, before anything else. It is the highest-credibility
hit and the cheapest fix: after the LLM generates both lists, run a label-level overlap check.
Any label that appears in both safety and non-safety for the same call gets flagged and held
for a reviewer to decide which bucket (or neither) it belongs in. This would have caught
every example above with a simple set intersection.

Once that is resolved, add two fields to each extracted use case: a confidence score (0-1)
indicating how well the evidence supports the label as written, and a one-sentence plain-English
summary of what the quotes literally say. Anything with confidence below 0.70 or with a single
evidence quote goes into a review queue. Based on this dataset, that would cover roughly 15-20%
of items -- manageable without requiring a full re-read of every transcript.

Tagging each evidence quote's speaker type (customer vs. Voxel employee) at extraction time
would also help, both for quality review and for downstream users trying to separate demand
signals from product pitches.

---

*All analysis based on 99 JSON files in `safety-nonsafety/`. Code in `analysis.ipynb`.*
