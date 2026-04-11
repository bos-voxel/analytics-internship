Approach

1. Data Structuring

The dataset is a collection of JSON files, each representing one customer call with extracted safety and non-safety use cases. I wrote a simple Python script (process.py) to turn the data into a table. Each row represents one use case and includes:

meeting information
type (safety or non-safety)
label and description
supporting quotes

Since the evidence field is nested, I only kept the quote text to make it easier to read and analyze.

2. Cleaning & Normalization

The raw output has a lot of noise and inconsistency:

many labels mean the same thing but are written differently
labels are not at the same level (some are very specific, some are very general)
some entries are not real use cases (e.g., “follow up”)
in some cases, the quote does not clearly support the label

To fix this, I grouped similar labels into a small number of clear categories based on what the product is actually being used for. I also separated out a small “noise” category. I treated the data as imperfect but still useful, rather than fully accurate.

3. Analysis

Each meeting produces multiple use cases (about 7–8 on average), which means the same idea can show up multiple times.After grouping similar items, the main non-safety themes are:

Analytics & insights
Operational monitoring
Workflow & accountability
Smaller signals like video review/training and access control

This shows that customers are not only using the product for safety, but also for tracking operations, understanding trends, and taking action based on the data.

