# Voxel Analytics Internship: Data Pipeline Analysis

## 1. Executive Summary
*I reviewed these 99 meeting transcripts, from which I found the opportunities for high-value computer vision use. Our current model still has problems with data redundancy and loss. In this report, I included three opportunities for growth and how to improve accordingly.*

*My Approach: I used Python and Pandas (`analysis.ipynb`) to flatten the JSON transcripts, filter for non-safety operational keywords, and review the dataset for missing and duplicated data.*

## 2. Top 3 Non-Safety Product Opportunities
*The following three opportunities have the strongest "signal" with specific customer pain points.*

### A. Retail Loss Prevention
* **The Opportunity:** By offering camera dwell-time and item removal triggers, we can notify staff of potential theft of high-risk goods.
* **The Evidence:** Noel Dalton from Legacy Drive Fabrication suggested real-time alerts of the removal of high-risk goods, and Dakota Pierce suggested tracking whether the amount of time spent at lockup fixtures was too much.
* **The Value:** This identifies the risk before theft actually happens.

### B. Conveyor Jam Diagnostics
* **The Opportunity:** By providing pre-event video clips, we can move from "jam detection" to "jam diagnosis."
* **The Evidence:** Payton Granger from Orion Forge Industrial asked for a feature to view "the five seconds before that jam happened" to diagnose mechanical flow issues.
* **The Value:** This allows maintenance teams to identify the root cause and fix it.

### C. Operational Dock Door Monitoring
* **The Opportunity:** By offering surrounding-awareness for "dock plates," we can reduce false-positive alarms on open dock doors.
* **The Evidence:** Blake Sinclair from Masonline Supply expressed frustration with false alarms during loading. The Voxel rep confirmed that the current AI cannot distinguish when a dock plate is actively in use.
* **The Value:** This improves the efficiency of alerting and building trust from customers by eliminating false-positive alarms.

## 3. Data Quality
*I reviewed output (500+ records) and found three critical failure points in the current LLM:*

### A. Missing Evidence
* **Finding:** 62 quotes missing either a `speaker` or `timestamp`.
* **Problem:** The pipeline finds the text but fails to link it back to the specific moment.
* **Impact:** PMs and Engineers cannot understand the context of the customer's request.

### B. High Redundancy
* **Finding:** 56 duplicate labels within the same transcripts.
* **Problem:** The LLM often extracts the same insight multiple times in a single meeting.
* **Impact:** This will bring useless insights that show the wrong market demand.

### C. Lack of Label Normalization
* **Finding:** Labels are long or unique sentences.
* **Problem:** Labels are hard to categorize similar requests.
* **Impact:** It is difficult to see overall trends because of unique labels.

## 4. Recommendations for Pipeline Improvement
* **Standardize Schema:** Update the pipeline to use strict JSON schema validation for mandatory fields.
* **Remove duplication:** Merge duplicate labels within the same file before entering the database.
* **Normalize Label:** Create a list of labels and the LLM should choose one or more from it.