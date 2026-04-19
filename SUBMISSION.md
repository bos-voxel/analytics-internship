# Submission Notes

This repo contains these files:

- `MEMO.md`: the main written answer
- `analysis/analyze_takehome.py`: the script used to analyze the data
- `analysis/output/normalized_use_cases.csv`: flattened and cleaned row-level view
- `analysis/output/theme_summary.csv`: theme-level summary
- `analysis/output/trust_gated_theme_summary.csv`: same themes after filtering weaker rows
- `analysis/output/quality_flags.csv`: rows flagged for review
- `analysis/output/theme_raw_vs_trust_gated.png`: raw theme counts vs cleaned theme counts
- `analysis/output/trust_funnel.png`: how the non-safety set shrinks under review checks

## What was done:

- Read all 99 JSON files in `safety-nonsafety/`
- Flattened safety and non-safety use cases into 1 table
- Grouped messy labels into a small set of practical themes
- Used speaker email domains to separate customer-voiced evidence from Voxel-only evidence
- Flagged rows with 4 common problems:
  - exact safety/non-safety overlap
  - Voxel-only evidence
  - thin evidence (`<=1` quote)
  - admin/commercial/implementation noise
- Used that cleaned view to rank the strongest adjacent opportunities

## Why this approach

The raw extraction output is too noisy to count directly. Almost every non-safety label is unique, and some rows are really product pitches or account-management notes rather than clear customer demand. The extra cleanup step makes the final memo much more defensible.
