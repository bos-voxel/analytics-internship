# Submission notes

## What I did
1. Wrote `analysis/parse.py` (stdlib only, ~80 lines) to flatten the 99 JSONs into one row per extracted use case, with `call_id`, `bucket`, `label`, `description`, `n_evidence`, the joined evidence quotes, and the email domains of the evidence speakers.
2. Dumped a handful of CSVs/text files into `analysis/out/` to work from interactively: full flattened table, nonsafety-only subset, label frequencies, evidence-thin (≤1 quote) rows, per-call summary, exact cross-bucket label collisions, customer domain counts.
3. Skimmed all 99 calls via the dumped tables; read about 10 calls in detail to verify whether the labels held up against the actual evidence quotes. The most interesting findings in the memo all came from this manual reading rather than from aggregate stats.
4. Tagged use cases by concept family with a regex pass (door/dock, operational flow, integration, security, etc.), since the raw labels are essentially per-call free-text and unsuitable for direct aggregation.
5. Wrote the memo in `MEMO.md`.

## Key choices and trade-offs
- **No semantic clustering / no embeddings.** I considered embedding the 658 distinct labels and clustering them, but with that few strings the regex pass was faster, debuggable, and gave me hooks for spot-checking. The trade-off is that my concept counts are probably ±20%. I made the limitation explicit in the memo.
- **"Calls" not "rows" as the unit of frequency.** Calls is more honest because the extractor produces a variable number of rows per call, and double-counts within calls in places.
- **Did not dedupe customers across recurring syncs.** Some customers show up in multiple bi-weekly check-ins and inflate certain themes. Doing this properly would need a customer-id mapping I don't have.
- **The top 3 opportunities are interpretive picks.** Door/dock duration, operational flow, and data plumbing each have ≥10 supporting calls, are substantially distinct from the current safety roadmap, and plausibly run on the camera infrastructure Voxel already deploys. Other defensible picks: shrink/damage (excluded because already on the roadmap), food hygiene (excluded because only 5 calls — kept as honourable mention).
- **I found the data quality problems by reading, not by counting.** The hot-desk-as-use-case finding, the same-call double-count, the proper-noun leakage, the negation extraction — none of these come out of the aggregates. They come out of clicking into individual files and noticing that the label disagrees with the quotes. That's the bit I'd want to talk about in interview.

## Files
- `MEMO.md` — the actual answer.
- `SUBMISSION.md` — this file.
- `analysis/parse.py` — the script that builds everything in `analysis/out/`.
- `analysis/out/` — intermediate CSVs and text dumps I worked from. Not strictly needed to read the memo, but the per-call summary and the cross-bucket file are the two I'd open first.
- `safety-nonsafety/` — original data, untouched.

## Things I noticed but cut from the memo for length
- Meeting metadata is internally inconsistent in places. File `1ffac178-0eee-4534-8fac-8babb3831770.json` has the title "Voxel Ai + Iron Harbor Fleet Harbor Manufacturing", but the customer's email domain is `crownharbormanufacturing.com`. Worth a sanity-check on the anonymization step — it suggests the meeting title and the speaker fields were anonymized by different passes that didn't agree.
- The single-evidence-quote rate (~15% of all use cases) is an obvious quality flag, but on its own it's a weak one. The hot-desk example has *9* evidence quotes and is still wrong, and several genuine use cases I read had only one quote because the call didn't dwell on them. Quote count and quality are only loosely correlated.
- I was surprised how many labels are basically sales-process meta rather than product use cases ("Run a trial before broader rollout", "Cost-sensitive vendor evaluation", "Contract renewal language clarification", "Update contracts to reflect new leadership"). About 60 labels by my count contain training/onboarding/rollout/business-case keywords. Filtering those out before aggregation would meaningfully shrink the nonsafety pile and clean up the picture.
