# Submission Notes

I approached this as a cleanup and review exercise rather than a modeling exercise. The raw extraction labels were too noisy to compare directly, so I first flattened the JSON files into a use-case-level table and then grouped similar labels into a smaller taxonomy.

The main analysis file is `analysis.py`. It reads the JSON files in `safety-nonsafety/` and writes:

- `normalized_use_cases.csv`: one row per extracted use case, with metadata, original label, evidence counts, normalized category, and quality flags
- `taxonomy_summary.csv`: count of use cases by safety/non-safety bucket and normalized category
- `quality_issues.csv`: rows flagged for review, with manual notes for a sample of the most important issue types
- `quality_issue_summary.csv`: count of quality issue types

I used a simple rule-based taxonomy instead of trying to overfit the categories. The goal was to make the noisy label set easier to reason about, not to produce a perfect classifier. I kept the taxonomy intentionally simple because a more complicated classifier would create a false sense of precision on a small, noisy dataset. I then manually reviewed a subset of flagged rows, especially rows that looked like admin/commercial chatter, safety-adjacent misclassifications, platform features, Voxel-only evidence, or unclear cases.

My memo is in `MEMO.md`. The top three opportunity areas I recommend are:

1. Reporting, analytics, and leadership visibility
2. Action management, accountability, and follow-up workflow
3. Door, dock, yard, and operational-flow monitoring

The biggest caveat is that I do not fully trust the extraction output as-is. Many rows are supported only by Voxel speaker quotes, and some non-safety rows look like safety use cases, platform features, or sales/implementation discussion rather than real customer opportunities. I treated the automated output as a way to find themes, then used evidence review to decide how much weight to give each theme.
