# Submission Notes

## Approach

I started by reading a cross-section of the raw JSON files -- a few small ones, a few large
ones, a few edge cases based on file size -- before writing any code. That upfront reading
is where the quality issues came from, not from running an analysis script first.

The biggest problem I found wasn't what I expected: the pipeline
is duplicating entire use cases -- same label, same description, same evidence -- into both
the safety and non-safety list for the same call. I confirmed it in at least four files by
hand and the notebook quantifies it across all 99. That is a different class of problem than
the soft issues (vague labels, thin evidence) that the assignment hints at.

The analysis notebook (`analysis.ipynb`) covers:
- Basic dataset counts and date range
- Four quality issues with programmatic checks for each (empty calls, cross-bucket duplicates,
  thin evidence, speaker skew)
- A normalized view of non-safety labels grouped by theme, with counts by distinct call
- The top 3 opportunities with customer quotes pulled directly from the evidence
- A workflow improvement recommendation

The memo (`memo.md`) is the business-facing version of the same findings.

## Assumptions

- Speakers at `@voxelai.com` domains are Voxel employees. All other domains are customers.
  "Operations Conference Room 2" and similar labels are transcript anonymization artifacts;
  I treated those as unattributed rather than customer evidence.
- A use case with one quote under 10 words is flagged as thin evidence. The threshold is
  a judgment call; the cases it flags are genuinely problematic regardless of the cutoff.
- Files with zero extractions are counted separately. They may be real calls where nothing
  was said, or they may be internal meetings or pipeline failures. I did not treat them as
  evidence of an extraction bug on their own.
- The keyword-based taxonomy in the notebook is intentionally coarse. The goal is to size
  themes for a product or GTM conversation, not to build a rigorous classifier.

## Files

- `analysis.ipynb` -- main analysis notebook
- `memo.md` -- business memo
- `SUBMISSION.md` -- this file
