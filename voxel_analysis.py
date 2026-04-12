import json
import os
import re
from collections import defaultdict
from itertools import combinations
import pandas as pd

DATA_DIR = "safety-nonsafety"

if not os.path.isdir(DATA_DIR):
    raise FileNotFoundError(
        f"Data directory '{DATA_DIR}' not found. "
        "Run this script from the repo root where the safety-nonsafety folder exists."
    )

# Theme taxonomy for NON-SAFETY / ADJACENT opportunities
# These are lightweight heuristic buckets.
# We use them to impose structure on a fragmented label space.

THEMES = {
    "Reporting & Multi-Site Analytics": [
    "report", "reporting", "dashboard", "benchmark",
    "executive", "cross-site", "cross facility", "cross-facility",
    "multi-site", "multi site", "export", "year-over-year",
    "year over year", "email summar", "kpi", "pdf", "csv",
    "subscribe", "subscriptions", "historical data", "leading indicators"
   ],
    "Workflow & Action Management": [
        "action", "assign", "assignment", "accountability",
        "corrective", "coaching", "follow-up", "follow up",
        "due date", "workflow", "reminder", "overdue",
        "role-based access", "role based access", "track progress",
        "monitor progress", "close out", "owner", "cc"
    ],
    "Operational Monitoring": [
        "open door", "doors open", "door open", "parking duration",
        "dwell time", "conveyor", "cold storage", "dock door",
        "trailer", "aisle", "obstruction", "pallet", "flow",
        "turnaround", "detention", "idle", "idling", "heat map",
        "heatmap", "parking", "product condition"
    ],
    "Video & Investigation Support": [
        "video", "footage", "retrieve", "retrieval", "investigation",
        "claim", "claims", "ap claims", "exoneration", "historical review",
        "review incidents", "incident review", "evidence"
    ],
    "Adoption / Change Management": [
        "adoption", "usage", "onboarding", "training",
        "change management", "leadership storytelling", "platform login",
        "usage analytics"
    ],
    "Security & Loss Prevention": [
        "security", "after-hours", "after hours", "unauthorized",
        "restricted area", "theft", "loss prevention", "license plate",
        "perimeter", "shrink"
    ],
    "Integration & Technical Infra": [
        "integration", "integrate", "api", "existing camera",
        "camera platform", "it onboarding", "minimize it burden",
        "velocityehs", "ehs", "vms", "nvr", "bi integration"
    ],
    "Quality / Damage / Condition": [
        "product damage", "infrastructure damage", "rack damage",
        "property damage", "product condition", "quality control",
        "quality inspection", "visual inspection"
    ],
}

# Terms that strongly suggest a fundamentally SAFETY-core item.
# If these show up in a NON-SAFETY label, it may be misbucketed.

SAFETY_CORE_TERMS = [
    "safety", "injury", "hazard", "ergonomic", "ppe",
    "near-miss", "near miss", "fire", "evacuation", "collision"
]

# Terms that often indicate admin / commercial / relationship
# chatter rather than a real product use case.

ADMIN_COMMERCIAL_TERMS = [
    "contract renewal", "responsive customer support", "customer support",
    "troubleshoot", "troubleshooting", "customer success",
    "longer-term commercial", "longer term commercial",
    "update contract", "timing follow-up", "timing follow up",
    "vendor evaluation", "business case support",
    "internal stakeholders", "commercial options"
]

# Stopwords for rough Jaccard similarity on labels
STOPWORDS = {
    "and", "the", "for", "to", "of", "in", "a", "an", "with", "via", "or",
    "use", "using", "by", "track", "tracking", "monitor", "monitoring",
    "safety", "data", "system", "platform", "support", "management"
}

# HELPERS

def load_calls(data_dir):
    """
    Load all JSON call files.
    Returns a list of call dictionaries.
    """
    calls = []

    for fname in os.listdir(data_dir):
        if fname.endswith(".json"):
            path = os.path.join(data_dir, fname)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            data["_file"] = fname
            calls.append(data)

    return calls


def normalize_text(text):
    """Lowercase and collapse whitespace for easier matching."""
    if text is None:
        return ""
    text = str(text).lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def get_theme(label, description=""):
    """
    Map a non-safety use case into one of our manual opportunity themes.
    This is a heuristic taxonomy, not a perfect classifier.
    """
    text = normalize_text(label) + " " + normalize_text(description)

    for theme, keywords in THEMES.items():
        if any(kw in text for kw in keywords):
            return theme

    return "Other / Noise"

def flatten_calls(calls):
    """
    Convert nested JSON into a row-level table.
    One row = one extracted use case.
    """
    rows = []

    for call in calls:
        meeting_title = call.get("meeting_title", "")
        start_time = call.get("start_time", "")
        extraction = call.get("extraction", {})

        for bucket_name, uc_type in [
            ("safety_use_cases", "safety"),
            ("nonsafety_use_cases", "nonsafety"),
        ]:
            for uc in extraction.get(bucket_name, []):
                evidence = uc.get("evidence", [])

                quotes = []
                speakers = []
                timestamps = []

                for ev in evidence:
                    quote = ev.get("quote", "") if isinstance(ev, dict) else ""
                    speaker = ev.get("speaker", "") if isinstance(ev, dict) else ""
                    timestamp = ev.get("timestamp", "") if isinstance(ev, dict) else ""

                    quotes.append(quote)
                    speakers.append(speaker)
                    timestamps.append(timestamp)

                rows.append({
                    "file": call.get("_file", ""),
                    "meeting_title": meeting_title,
                    "start_time": start_time,
                    "type": uc_type,
                    "label": uc.get("label", ""),
                    "description": uc.get("description", ""),
                    "evidence_count": len(evidence),
                    "quotes": quotes,
                    "speakers": speakers,
                    "timestamps": timestamps,
                    "theme": get_theme(uc.get("label", ""), uc.get("description", "")) if uc_type == "nonsafety" else ""
                })

    return pd.DataFrame(rows)


def label_token_set(label):
    """
    Convert label text to a set of meaningful tokens.
    Used for approximate duplicate detection.
    """
    tokens = re.findall(r"[a-z0-9]+", normalize_text(label))
    return {t for t in tokens if t not in STOPWORDS and len(t) > 2}


def jaccard_similarity(a, b):
    """Jaccard similarity for two token sets."""
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)

# MAIN ANALYSIS

calls = load_calls(DATA_DIR)

print(f"Loaded {len(calls)} calls")

df = flatten_calls(calls)

# Basic dataset stats
total_safety = (df["type"] == "safety").sum()
total_nonsafety = (df["type"] == "nonsafety").sum()

print("\n================ BASIC DATASET STATS ================\n")
print(f"Total extracted use cases : {len(df)}")
print(f"Safety use cases          : {total_safety}")
print(f"Non-safety use cases      : {total_nonsafety}")

# Unique label stats
ns_df = df[df["type"] == "nonsafety"].copy()
s_df = df[df["type"] == "safety"].copy()

unique_ns_labels = ns_df["label"].nunique()
unique_s_labels = s_df["label"].nunique()

print(f"Unique non-safety labels  : {unique_ns_labels}")
print(f"Unique safety labels      : {unique_s_labels}")

if len(ns_df) > 0:
    unique_rate = unique_ns_labels / len(ns_df)
    print(f"Non-safety label unique rate: {unique_rate:.1%}")

# Calls with zero extracted UCs by bucket
calls_zero_ns = sum(
    1 for c in calls if not c.get("extraction", {}).get("nonsafety_use_cases", [])
)
calls_zero_s = sum(
    1 for c in calls if not c.get("extraction", {}).get("safety_use_cases", [])
)
calls_zero_both = [
    c.get("meeting_title", "")
    for c in calls
    if not c.get("extraction", {}).get("nonsafety_use_cases", [])
    and not c.get("extraction", {}).get("safety_use_cases", [])
]

print(f"Calls with 0 non-safety UCs: {calls_zero_ns}")
print(f"Calls with 0 safety UCs    : {calls_zero_s}")
print(f"Calls with 0 use cases in both buckets: {len(calls_zero_both)}")

# Top raw non-safety labels

print("\n================ TOP RAW NON-SAFETY LABELS ================\n")
print(ns_df["label"].value_counts().head(20))

# Theme distribution by distinct calls

theme_calls = defaultdict(set)

for _, row in ns_df.iterrows():
    theme_calls[row["theme"]].add(row["meeting_title"])

theme_summary = []
for theme, call_set in theme_calls.items():
    theme_summary.append({
        "theme": theme,
        "distinct_calls": len(call_set),
        "share_of_calls": len(call_set) / len(calls)
    })

theme_df = pd.DataFrame(theme_summary).sort_values(
    by="distinct_calls", ascending=False
)

print("\n================ NON-SAFETY THEMES BY DISTINCT CALLS ================\n")
print(theme_df.to_string(index=False))

# Cross-bucket exact overlap:
# same label appears in both safety and non-safety in one call

cross_bucket_calls = []

for call in calls:
    extraction = call.get("extraction", {})
    safety_labels = {
        normalize_text(uc.get("label", ""))
        for uc in extraction.get("safety_use_cases", [])
    }
    nonsafety_labels = {
        normalize_text(uc.get("label", ""))
        for uc in extraction.get("nonsafety_use_cases", [])
    }

    overlap = safety_labels & nonsafety_labels
    if overlap:
        cross_bucket_calls.append({
            "meeting_title": call.get("meeting_title", ""),
            "overlap_labels": sorted(list(overlap))
        })

print("\n================ CROSS-BUCKET EXACT DUPLICATION ================\n")
print(f"Calls where the SAME label appears in both buckets: {len(cross_bucket_calls)}")
if len(calls) > 0:
    print(f"Share of all calls: {len(cross_bucket_calls) / len(calls):.1%}")

print("\nExamples:")
for item in cross_bucket_calls[:8]:
    print(f"- {item['meeting_title']}")
    for label in item["overlap_labels"]:
        print(f'    -> "{label}"')

# Near-duplicate non-safety labels using Jaccard similarity

all_ns_labels = sorted(ns_df["label"].dropna().unique())
label_word_sets = [(label, label_token_set(label)) for label in all_ns_labels]

near_dups = []
for (l1, w1), (l2, w2) in combinations(label_word_sets, 2):
    if len(w1) > 1 and len(w2) > 1:
        j = jaccard_similarity(w1, w2)
        if j > 0.45 and l1 != l2:
            near_dups.append((round(j, 2), l1, l2))

near_dups.sort(reverse=True)

print("\n================ NEAR-DUPLICATE NON-SAFETY LABELS ================\n")
print(f"Near-duplicate concept pairs (Jaccard > 0.45): {len(near_dups)}")
print("Examples:")
for j, l1, l2 in near_dups[:12]:
    print(f'[{j:.2f}] "{l1}"')
    print(f'       vs "{l2}"')

# Short / weak evidence check
# Heuristic: very short quotes often do not strongly support the UC

weak_evidence = []

for call in calls:
    for uc in call.get("extraction", {}).get("nonsafety_use_cases", []):
        for ev in uc.get("evidence", []):
            quote = ev.get("quote", "") if isinstance(ev, dict) else ""
            if len(quote.strip()) < 35:
                weak_evidence.append({
                    "meeting_title": call.get("meeting_title", ""),
                    "label": uc.get("label", ""),
                    "quote": quote
                })

print("\n================ WEAK EVIDENCE CHECK ================\n")
print(f"Non-safety evidence quotes under 35 chars: {len(weak_evidence)}")
print("Examples:")
for item in weak_evidence[:10]:
    print(f'Label: {item["label"]}')
    print(f'Quote: "{item["quote"]}"\n')

# Apparent safety-core items placed in NON-SAFETY

misclassified_safety_core = []

for _, row in ns_df.iterrows():
    label_text = normalize_text(row["label"])
    if any(re.search(rf"\b{re.escape(term)}\b", label_text) for term in SAFETY_CORE_TERMS):
        misclassified_safety_core.append({
            "meeting_title": row["meeting_title"],
            "label": row["label"]
        })

print("\n================ SAFETY-CORE ITEMS INSIDE NON-SAFETY ================\n")
print(f"Non-safety items with strong safety-core language: {len(misclassified_safety_core)}")
for item in misclassified_safety_core[:15]:
    print(f'"{item["label"]}"')
    print(f'  in: {item["meeting_title"]}')

# Admin / commercial noise in NON-SAFETY

admin_noise = []

for _, row in ns_df.iterrows():
    text = normalize_text(row["label"]) + " " + normalize_text(row["description"])
    if any(term in text for term in ADMIN_COMMERCIAL_TERMS):
        admin_noise.append({
            "meeting_title": row["meeting_title"],
            "label": row["label"]
        })

print("\n================ ADMIN / COMMERCIAL NOISE ================\n")
print(f"Admin/commercial items extracted as non-safety use cases: {len(admin_noise)}")
for item in admin_noise[:15]:
    print(f'"{item["label"]}" -- {item["meeting_title"]}')

# TOP 3 opportunities 

# 1. Reporting & Multi-Site Analytics
# 2. Workflow & Action Management
# 3. Operational Monitoring
# because those are the clearest and most scalable adjacent themes.

TOP_OPPORTUNITIES = [
    "Reporting & Multi-Site Analytics",
    "Workflow & Action Management",
    "Operational Monitoring",
]

print("\n================ TOP 3 NON-SAFETY / ADJACENT OPPORTUNITIES ================\n")

for theme in TOP_OPPORTUNITIES:
    subset = ns_df[ns_df["theme"] == theme].copy()
    distinct_calls = subset["meeting_title"].nunique()
    share = distinct_calls / len(calls) if len(calls) > 0 else 0

    print(f"=== {theme} ===")
    print(f"Distinct calls: {distinct_calls} ({share:.1%} of all calls)")

    # NOTE:
    # Sample labels shown below are not curated or representative examples.
    # They are simply the first few labels returned by the keyword-based theme match.
    # Due to broad keyword matching, some labels may appear in a theme even if they
    # are only loosely related (e.g., matched via words in the description).
    # This does not affect the distinct-call counts used for opportunity ranking,
    # which are the primary metric used in the analysis.

    print("Sample labels:")
    for label in subset["label"].drop_duplicates().head(5):
        print(f"  - {label}")

    print("Sample evidence:")
    shown = 0
    for _, row in subset.iterrows():
        for q in row["quotes"]:
            if q and shown < 4:
                print(f'  "{q[:160]}"')
                shown += 1
        if shown >= 4:
            break
    print()

# SAVE OUTPUTS FOR MEMO / REVIEW

outputs_dir = "outputs"
os.makedirs(outputs_dir, exist_ok=True)

# Save row-level flattened data
df_to_save = df.copy()
df_to_save["quotes"] = df_to_save["quotes"].apply(lambda x: " || ".join(x))
df_to_save["speakers"] = df_to_save["speakers"].apply(lambda x: " || ".join(x))
df_to_save["timestamps"] = df_to_save["timestamps"].apply(lambda x: " || ".join(x))
df_to_save.to_csv(os.path.join(outputs_dir, "flattened_use_cases.csv"), index=False)

# Save theme summary
theme_df.to_csv(os.path.join(outputs_dir, "theme_summary_by_distinct_calls.csv"), index=False)

# Save cross-bucket overlap
pd.DataFrame(cross_bucket_calls).to_csv(
    os.path.join(outputs_dir, "cross_bucket_exact_overlap.csv"),
    index=False
)

# Save weak evidence examples
pd.DataFrame(weak_evidence).to_csv(
    os.path.join(outputs_dir, "weak_evidence_examples.csv"),
    index=False
)

# Save safety-core-in-nonsafety examples
pd.DataFrame(misclassified_safety_core).to_csv(
    os.path.join(outputs_dir, "safety_core_inside_nonsafety.csv"),
    index=False
)

# Save admin/commercial noise examples
pd.DataFrame(admin_noise).to_csv(
    os.path.join(outputs_dir, "admin_commercial_noise.csv"),
    index=False
)

print("\n================ FILES SAVED ================\n")
print("Saved CSV outputs in ./outputs/")