# Submission notes

I kept this pretty lightweight and tried to use the full dataset instead of hand picking a few examples.

What I did:

- Flatten all 99 JSON files into one row per extracted use case.
- Reviewed the non safety rows across the full dataset, not just a sample.
- Group similar labels into broader buckets so repeated ideas were easier to count.
- Split recurring customer problems from workflow requests, rollout / buying process discussion, and obvious noise.
- Write the memo off the cleaned view rather than the raw labels.

A few judgment calls:

- I did not treat every extracted "use case" as equal signal. A lot of rows are really feature requests, implementation details, or commercial/admin discussion.
- I did not try to build a perfect taxonomy. I just wanted enough structure to answer the business question cleanly.
- If something only showed up once and sounded very customer specific, I usually left it out of the top three unless it lined up with a broader pattern.
- I used the script to flatten the data and avoid hand counting mistakes once the labels were grouped.

Files included:

- `memo.md`: short write-up answering the two business questions
- `analysis/build_normalized_view.py`: script used to flatten and normalize the extracted labels
- `outputs/normalized_use_cases.csv`: cleaned row level output
- `outputs/summary_by_family.csv`: grouped summary used for the memo
- `outputs/quality_summary.md`: quick QA summary of the extraction output
