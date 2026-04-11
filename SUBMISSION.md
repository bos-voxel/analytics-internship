**My Approach**

I had 99 JSON files, roughly 702 rows across 92 API calls. But counting at the row level felt wrong. I'd end up counting the same label multiple times within a single call, which would skew the whole picture. So I shifted to call-level counts.

**The data quality problem**  
The raw labels were messy. 659 unique labels with overlap, contradictions, and a lot of one-off descriptions that didn't cluster anywhere. I didn't trust them as-is, so I started with a sanity check. Built a simple flattening process and audited what was actually there.

**First normalization pass**  
I mapped similar labels to categories. And the 'other' column was at 50%, which was a problem. Either my categories were too narrow or the data was genuinely messy. Probably both. So I went again, tried a different method.

**Second normalization pass**  
I tightened the mapping rules, added more specific patterns, validated across the full call set (not just spot-checking). Eventually 'other' came down to 13.4%, which felt more useful as more data was considered in this case.

**Why These Choices Mattered**
* **Call-level counts** keptt me from overcounting. If a label shows up three times in one API call, that's one signal, not three. It gave the actual diversity of what was seen.
* **The second pass** wasn't actually perfect. It was because the first pass left too much signal on the table. My heuristics were too loose, so I tightened them, so that I could aggregate more stuff.
* **Separating opportunity from artifact** mattered because infrastructure noise looks a lot like real use cases. A user might mention something once because it's a pain point, and once just because they're describing how the system works. Those are different things.

**What I Actually Focused On**
* Non-safety use cases
* Patterns repeating across multiple calls
* Ignoring anything that only showed up once or twice
* Finding signal that looked real, not rare mentions

**What's Still Uncertain**
* About 13% lands in "other" even after the second pass, which means either we need more data to capture enough reality or the data is too messy.
* Frequency doesn't equal business value. A label in 20 calls might be noise. One in two calls might be a crucial user need.
