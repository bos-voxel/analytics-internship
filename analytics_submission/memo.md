# Non-safety signal in customer calls  memo

**To:** Voxel AI (Research & Analytics)  
**From:** Adyasha Mishra
**Date:** April 11, 2026  
**Re:** Themes and trust in extracted use cases (92 anonymized calls)

## Bottom line

Across 79 calls with at least one non-safety extraction, the clearest **customer-driven** adjacent demand clusters into **operational efficiency** (dock, idle time, congestion, reducing manual video review), **security and loss prevention** (after-hours presence, no-pedestrian zones, register areas), and **workflow and action management** (assignments, due dates, coaching loops, accountability for follow-through). I would **not** treat raw label strings as a reliable frequency table: 228 unique labels for 231 rows means the taxonomy is almost entirely singletons. After normalizing into six coarse themes and flagging evidence and speaker issues, the same stories repeat often enough to inform roadmap and GTM prioritization, with explicit uncertainty called out below.


## 1. Cleaned view (what I built)

I flattened every JSON to one row per extracted use case, kept meeting metadata, and filtered to `nonsafety_use_cases`. Each row includes:

- Original `label`, `description`, and joined evidence quotes  
- **`normalized_theme`**  six buckets from regex rules on label + description (operational flow; security/LP/access; workflow/actions; reporting/analytics; adoption/integration; quality/food/product condition)  
- **`overlaps_safety_bucket`**  same call has a safety label with high token overlap (Jaccard ≥ 0.5) with this non-safety label  
- **`support_ratio`**  share of substantive words in the label that appear in the evidence text (rough alignment check)  
- **`any_voxel_speaker` / `all_voxel_speakers`**  whether Voxel staff appear on snippets (product demo vs. customer-initiated language)  
- **`confidence_score`**  simple blend of evidence count, support ratio, and speaker mix (higher when customer-only and quotes back the label)

Deliverable: `cleaned_nonsafety_view.csv`, produced by `analysis.py`.

**Assumptions:** Regex themes are a pragmatic cut, not ground truth; overlapping buckets (e.g. “boards” vs. “actions”) are acceptable at this grain. Year is parsed from `start_time` for trend tables only.


## 2. Main quality issues in the extraction output

1. **Unstable labeling**  Nearly every label appears once; automated clustering without normalization would mostly be noise.  
2. **Thin or sales-heavy evidence**  In this pass, 84 rows have ≤2 quotes; 74 rows have only Voxel-attributed evidence, which reads as **supply-side** narration more than validated customer demand.  
3. **Weak label–evidence fit**  48 rows have support_ratio below 0.5 (label wording not reflected in quotes).  
4. **Safety / non-safety bleed**  48 non-safety rows overlap strongly with a safety label on the same call, matching the README’s “same concept in both buckets” issue.  
5. **Overstatement risk**  Several rows summarize multi-step product stories; the model often collapses them into crisp “use cases” that sound more committed than the transcript tone.

These flags do not mean the extractions are useless; they mean **trust should be conditional** on flags and on reading a sample of quotes, not on label counts alone.

## 3. Top three adjacent opportunities (with evidence)

**1. Operational flow and productivity**  
Customers repeatedly anchor on **time, throughput, and cameras as a substitute for standing watch**  docks, idle equipment, congestion, and “stop staring at feeds.” Example: on an intro call, the prospect described many people who “just stare at camera footage and waste a bunch of time” and framed the goal as saving that time through automation rather than dedicated monitoring staff. Forklift idle time and parking/dwell behavior show up as explicit asks elsewhere in the cleaned file.

**2. Security, LP, and access control**  
Non-safety extractions often blend **retail and yard security** with safety language. Customer-side examples include **no-pedestrian zones** framed as usable for “safety or security,” **after-hours presence**, and **behind-the-register / counter access** rules. Security/LP grew from 5 mentions in 2022 to 12 in 2024, the sharpest increase of any theme  with a notable acceleration in the most recent year. Treat that as directional only until validated on a larger sample.

**3. Workflow and action management**  
This theme is **substantial in the table** (51 rows; 17 customer-voice only) and maps cleanly to product motion: **actions with owners and due dates**, **coaching and accountability** (who completed which assignments), **incident investigation and evidence packaging**, and asks for **reminders and nudges** when work stalls. Much of the language still appears in **demo-heavy** calls, so I weight rows with customer-attributed evidence more heavily  but the pattern is repeated enough to rank alongside ops and LP as a third pillar.

*Also worth watching (not top three):* **quality / food / product condition** is specific where it appears (e.g. cooler doors, QC-style visual inspection) but thin here (7 rows; 2 customer-voice)  better framed as a **longer-horizon expansion wedge** than a primary bet from this slice. Generic **reporting and analytics** language is common but often tracks **Voxel explaining** dashboards and exports; I kept it in the taxonomy for completeness but weighted **customer-only** rows higher when judging demand.


## 4. One practical improvement to extraction or review

Add an **automatic review queue** in the pipeline (or human QA step) for rows that hit **any two of**: (a) `overlaps_safety_bucket`, (b) `support_ratio` below a threshold, (c) all evidence from internal speakers, (d) ≤2 evidence snippets. Reviewers would **confirm, merge, or downgrade** the label rather than blocking publish. That step is fast to implement, directly targets the failure modes above, and scales better than retraining the extractor immediately.


## Uncertainty

Sample size is modest; year buckets are noisy; speaker attribution is inferred from email domains in the anonymized snippets. The memo prioritizes **judgment and communication** over false precision, per the brief.
