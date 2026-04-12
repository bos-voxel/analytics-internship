# Approach

## 1. Data Structuring & Normalization

I loaded all JSON files and converted them into a structured dataframe, where each row represents one use case with its associated meeting, type, label, and supporting quote.

I also normalized the labels (`label_clean`) by lowercasing and removing punctuation to reduce variation across similar labels.


---

## 2. Label Quality Assessment

Next, I took a quick look at the dataset, how many rows there are, how many unique labels, and how many meetings.

I also checked label and quote length to get a sense of how consistent (or inconsistent) the extracted content is.

---

## 3. Label Quality Assessment

Before aggregation, I evaluated the quality of extracted labels.

I observed:
- duplicate or slightly different labels describing the same concept  
- inconsistent level of detail across labels  
- very short or vague quotes  
- overlap between safety and nonsafety labels  

These issues indicate that the extraction output is noisy and not directly reliable for analysis.

---

## 4. Taxonomy Design

I grouped labels into functional categories using a rule-based approach:

- Workflow  
- Analysis  
- System  
- Operations  
- Investigation  
- Detection  
- Other  

The goal was to organize use cases based on functional intent rather than raw wording.

---

## 5. Focus on Non-Safety Signals

To identify adjacent opportunities, I focused on nonsafety use cases.

I evaluated categories using both:
- frequency (total mentions)  
- coverage (number of meetings)  

This helps identify patterns that recur across multiple customer calls rather than one-off mentions.


---

## 6. Qualitative Validation

After identifying the main categories, I went back and looked at real examples (labels+quotes).

This step was mainly to sanity-check:
- whether the grouping makes sense  
- whether the signals are actually supported by what customers said    

---

## 7. Iterative Refinement

After the first pass, a lot of items were still in Other.

Instead of rebuilding everything, I looked at what was inside and split out a few clearer groups, like:
- AI / Model Capability  
- Deployment & Expansion  
- Customer Success  
- New Use Cases  
- Adoption & Enablement  

This made the results easier to interpret without overcomplicating things.

---

## 8. Final Insights

After refinement, three patterns kept showing up across different meetings:

- Analysis (dashboards, reporting)  
- Workflow (tracking, follow-ups)  
- System (integration into existing tools)  

These feel like consistent, cross-customer needs rather than noise.

---