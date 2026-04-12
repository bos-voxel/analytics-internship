# Submission

## Approach

The main challenge was label fragmentation: 649 unique labels across 692 use cases. I built a pipeline that cleans the data, groups labels into 25 categories, flags quality issues, and ranks nonsafety opportunities by customer signal strength.

Everything is in one notebook (`analysis.ipynb`), readable top to bottom.

## Pipeline

- **Load & filter:** 99 files in, 7 empty removed, 3 off-topic excluded, 89 industrial kept. Each file is scored against industrial, office, and CSM keyword lists. Highest score wins the classification. Files with safety use cases get a +3 industrial bonus since safety content is a strong industrial signal.
- **Flatten:** One row per use case. Parsed speaker emails to classify as Voxel, customer, or unknown.
- **Normalize labels:** 25 keyword-based categories (first match wins). Original labels kept as sub-labels.
- **Quality flags:** Checked for missing evidence, Voxel-only speakers, admin noise, cross-bucket duplicates, weak evidence. 56% of rows flagged.
- **Rank:** Nonsafety use cases ranked by call count and customer voice count. Confidence = HIGH if 3+ calls with customer voice present.

## Assumptions

- Voxel domain emails = Voxel employee, other emails = customer, no email = unknown
- Files classified by content keywords, not just title
- Admin labels (action items, follow-ups, onboarding) excluded from ranking but kept in full dataset
- The 25 categories are a judgment call, not a perfect taxonomy

## Files

| File | Description |
|------|-------------|
| `analysis.ipynb` | Full pipeline with outputs |
| `memo.md` | Business memo |
| `requirements.txt` | Just pandas |
| `output/*.csv` | All generated data (6 CSVs) |

## With more time

- Semantic check: do quotes actually support their labels?
- Time trends from the start_time field
- Second pass on category boundaries
