# Approach

## 1. Data Structuring & Normalization

I parsed all JSON files into a structured table where each row represents a single use case mention, including fields such as meeting, type (safety / nonsafety), label, description, and quote.

To improve consistency, I first normalized the labels by lowercasing, removing punctuation, and creating a cleaned version (`label_clean`). This allowed similar concepts with different phrasing to be grouped together.

This produced a clean and consistent view of the dataset suitable for aggregation.

---

## 2. Label Quality Assessment

Before categorization, I first looked at how the extracted labels actually were.

Key issues observed:

- **Duplicate / repetitive labels**  
  Similar concepts appear multiple times with slight variations, inflating counts.

- **Inconsistent granularity**  
  Some labels are very detailed while others are overly generic, making comparison difficult.

- **Low-information quotes**  
  Some supporting quotes (e.g., "Yes", "Okay") provide little context or evidence.

- **Mixed classification (safety vs nonsafety)**  
  Some labels appear in both categories, indicating ambiguity in extraction.

These issues suggest that the extraction output contains noise and inconsistency that must be handled before analysis.

---

## 3. Taxonomy Design

To organize the use cases, I built a rule-based taxonomy that groups labels into functional categories:

- Detection  
- Analysis  
- Workflow  
- System  
- Operations  
- Investigation  
- Other  

The taxonomy focuses on functional intent rather than surface wording, allowing semantically similar use cases to be grouped together.

---

## 4. Iterative Refinement

After applying the initial taxonomy, I observed that a large portion of entries fell into the "Other" category, indicating missing structure.

Instead of starting over, I looked at what was inside "Other" and added a few more categories based on recurring patterns:

- AI / Model Capability  
- Deployment & Expansion  
- Customer Success  
- New Use Cases  
- Adoption & Enablement  

This refinement improved coverage while preserving consistency.

---

## 5. Focus on Non-Safety Signals

To identify adjacent opportunities, I filtered the dataset to focus on nonsafety use cases.

I evaluated both:

- **Frequency (total mentions)**  
- **Coverage (number of unique meetings)**  

This helped distinguish between repeated mentions in a single conversation and patterns that consistently appear across customers.

---

## 6. Qualitative Validation

To validate the taxonomy, I reviewed representative labels and quotes from each category.

This ensured that:

- the categories are actually meaningful  
- the signals are real, not just keyword matches  
- insights reflect real user needs    

---

## 7. Insight Extraction

Using the refined taxonomy and nonsafety aggregation, I identified the strongest recurring patterns and prioritized them based on both frequency and coverage.

I also examined smaller but consistent categories as early signals of potential product expansion.

---

## 8. Suggested Improvement

A practical improvement would be to introduce a standardized taxonomy layer in the extraction pipeline.

By mapping raw extracted labels into consistent categories (e.g., workflow, analytics, system), this would:

- reduce duplication  
- make the output easier to understand  
- make aggregation much more reliable  

This could be implemented as a simple post-processing step on top of the current extraction.

---

## Summary

This approach combines structured data transformation, rule-based classification, iterative refinement, and qualitative validation to convert noisy extraction outputs into actionable insights, while also identifying opportunities to improve the extraction workflow.