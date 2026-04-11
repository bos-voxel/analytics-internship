# Submission

## Approach

For this assignment, I analyzed the provided JSON call data to evaluate the quality of AI-extracted use cases and identify meaningful non-safety opportunities.

My approach included:
- Parsing and structuring all JSON files
- Analyzing extracted labels and their frequency
- Identifying inconsistencies and fragmentation in labeling
- Grouping similar labels into broader categories using keyword-based normalization
- Deriving key patterns and business-relevant insights from these categories

## Key Observations

- Labels are highly fragmented, with most appearing only once or twice
- There is a lack of standardization, leading to inconsistent phrasing for similar concepts
- Safety and non-safety categories show overlap, indicating weak separation
- Many labels are overly abstract and not directly grounded in specific actions

## Files Included

- `analysis/` → Code used for parsing and analysis  
- `docs/memo.md` → Detailed analysis, insights, and recommendations  
- `SUBMISSION.md` → Summary of approach  

## Notes

The analysis focuses on identifying underlying patterns rather than relying on raw labels, as the extracted output is noisy and inconsistent.
