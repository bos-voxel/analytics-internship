# SUBMISSION.md

**Author:** Mitali Purwar  
**Repo:** analytics-internship (forked from bos-voxel)

---

## Files Submitted

| File | Purpose |
|---|---|
| `voxel_analysis.py` | Main analysis script — run from repo root |
| `memo.md` | 1-2 page business memo answering the two core questions |
| `SUBMISSION.md` | This file |
| `outputs/flattened_use_cases.csv` | Row-level table: one row per extracted use case, all buckets |
| `outputs/theme_summary_by_distinct_calls.csv` | Theme distribution — the primary opportunity signal |
| `outputs/cross_bucket_exact_overlap.csv` | Calls where the same label appears in both buckets |
| `outputs/weak_evidence_examples.csv` | Evidence quotes under 35 characters |
| `outputs/safety_core_inside_nonsafety.csv` | Non-safety labels with safety-core language |
| `outputs/admin_commercial_noise.csv` | Admin/vendor items extracted as product use cases |

---

## How to Run

```bash
# Clone the fork and navigate to the repo root
cd analytics-internship

# Install dependencies
pip install pandas

# Run the analysis
python voxel_analysis.py

# Outputs will be saved to ./outputs/
```

The script expects to be run from the repo root where the `safety-nonsafety/` folder lives. It will raise a clear error if the directory is not found.

---

## Approach

### Data Loading
All 99 JSON files were loaded directly from the `safety-nonsafety/` directory. Each file represents one customer call and contains meeting metadata plus nested `safety_use_cases` and `nonsafety_use_cases` arrays.

### Flattening
`flatten_calls()` converts the nested JSON into a flat DataFrame — one row per extracted use case — preserving all evidence quotes, speakers, and timestamps. This makes every subsequent analysis straightforward pandas operations.

### Theme Taxonomy
228 of 231 non-safety labels are unique, making raw frequency counts unreliable. To impose structure, I defined 8 product-relevant theme buckets plus an “Other / Noise” fallback using keyword matching on label text. The keywords were iteratively refined to reduce false positives. For example, broad terms like “analytics,” “trend,” and “stakeholder” were excluded from the Reporting theme after testing showed they captured unrelated items. Theme assignment uses a first-match rule, with themes ordered by relative specificity.

Theme counts are reported as **distinct calls per theme**, not raw label counts, because a single call can generate multiple labels for the same theme and would otherwise be double-counted.

### Quality Checks
Four checks were run on the non-safety bucket:

1. **Cross-bucket exact overlap** — label strings normalized and intersected per call
2. **Near-duplicate labels** — Jaccard similarity on token sets after stripping a domain-specific stopword list (including "monitoring," "tracking," "management," which are high-frequency but low-signal in this dataset)
3. **Safety-core misclassification** — word-boundary regex on the label text only (not descriptions) against a list of safety-specific terms; description-level matching was excluded after it produced too many false positives from product names and passing references
4. **Weak evidence** — quotes under 35 characters flagged as insufficient to establish customer intent

### Assumptions
- The 99 calls are a representative sample of Voxel's customer base, not a curated subset.
- "Opportunity" means a product or GTM signal, something Voxel could build toward or sell. Admin, vendor, and relationship management items are excluded on this basis.
- Theme keyword matching is a heuristic, not a classifier. The vocabulary was iterated against the actual label set and validated by reading representative examples. Counts should be treated as indicative, not precise.
- Distinct call count is a stronger signal than raw mention count for opportunity sizing, because it measures breadth of customer interest rather than how verbosely a single call discussed a topic.

### What Was Not Done
- No LLM was used to re-cluster or summarize labels. The theme taxonomy and quality checks are entirely rule-based and human-defined, so every number in the output can be traced back to specific labels and calls.
- No attempt was made to read or reconstruct the original call transcripts. The analysis is based entirely on the extracted JSON.
- No interactive dashboard or application was built. The CSV outputs were saved for a reviewer to spot-check any finding.

---

## Key Findings (Summary)

**Quality:** The extraction output has four material issues — a 98.7% unique label rate (no taxonomy), 24% cross-bucket duplication, ~26 safety-core items misbucketed as non-safety, and ~9 admin/commercial items treated as product use cases. Trust level is moderate to low without post-processing.

**Top 3 opportunities:**
1. **Workflow & Action Management** — 37 distinct calls (37%). Customers want a complete execution layer- assignment, ownership, due dates, reminders, and coaching loops. Currently incomplete; customers are confused by the existing UI.
2. **Reporting & Multi-Site Analytics** — 35 distinct calls (35%). Customers with multiple sites need executive roll-ups, exportable reports, and year-over-year trending. A platform depth gap, not a new product.
3. **Operational Monitoring** — 27 distinct calls (27%). Customers want to extend existing cameras to door duration, parking, aisle flow, and congestion — operational outcomes distinct from safety, targeting ops managers rather than EHS teams.

**Recommended fix:** Define a canonical ~25-label taxonomy and require the extractor to map to it, with an "Other" fallback and a lightweight human review step for cross-bucket conflicts and weak-evidence items.
