import os
import re
import json
import glob
import numpy as np
import pandas as pd

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(_SCRIPT_DIR, "..", "safety-nonsafety")

# Theme normalization: regex buckets on label + description.

THEME_PATTERNS = [
    (
        "Operational flow and productivity",
        r"open door|door open|parking duration|dwell|idle time|idling|congestion|"
        r"turnaround|turn-time|detention|obstruction|bottleneck|jam|pallet flow|"
        r"operational efficiency|operational analytics|movement patterns|productivity|"
        r"staffing|customer service area|downtime|early.*detect|equipment.*dock|"
        r"dock door|trailer pull|machine shutdown|equipment issue|equipment monitor|"
        r"automate.*camera|save staff|camera.*monitor|anomaly detect|operational improv|"
        r"efficiency gain|reduce.*manual|video review|camera coverage|blind spot|"
        r"rescop|cold storage|open dock|door.*duration|suppress|maintenance window|"
        r"no.parking|no parking|asset damage|rack.*collision|collision.*rack|"
        r"forklift|agv|laser.guided|pallet.*damage|damage.*prevent|intersection|"
        r"staff efficiency|mobile.*guidance|hotspot|standardize.*incident|"
        r"alert volume|false positive|re.scope|scope.*camera|re-scope|"
        r"continuous.*coverage|ai.*coverage|human observation|noise reduction|"
        r"selective.*scoping|use case.*scop|customer service alert|"
        r"cutting area|fabric cutting|hazard detect|liability.*floor|floor.*hazard|"
        r"product condition|product.*left out|left.*out.*long|monitoring.*dispersed|"
        r"dispersed.*facilit|movable camera|remote.*inspect|drone|"
        r"reduce injury|injury.*cost|liability.*cost|intervention|"
        r"accuracy|false positive|false negative|detection.*precision",
    ),
    (
        "Security, LP, and access control",
        r"security|restricted|after.hours|unauthorized|intrusion|license plate|"
        r"loss prevention|shrink|theft|tampering|behind registers|yard.internal|"
        r"yard gate|breach|perimeter|access control|facial recognition|"
        r"identity resolution|driver exonerat|exoneration|no.pedestrian|"
        r"no pedestrian|after hours presence|retail.*liability|liability.*retail|"
        r"front.of.store|retail floor",
    ),
    (
        "Workflow and action management",
        r"\baction\b|actions workflow|coaching|assign|due date|accountability|"
        r"follow.up|marker|near.miss|property damage|claims|evidence capture|"
        r"bookmarked clips|training content|lms|cornerstone|corrective action|"
        r"overdue|reminder.*action|action.*reminder|incident.*video|embed.*video|"
        r"video.*embed|investigation|timestamp|footage retrieval|incident log|"
        r"loop on|close the loop|change management|storytelling|leadership story|"
        r"before.after|data.*story|language localization|spanish|localization|"
        r"gamif|gamify|gamification|incentive|leaderboard|adoption.*behavior|"
        r"supervisor.*training|training.*supervisor|engagement|adoption.*support|"
        r"ongoing.*partner|customer success|advance.*notification|ui.*change|"
        r"platform.*change|partner.*rollout",
    ),
    (
        "Reporting and analytics",
        r"board|dashboard|report|reporting|summary|benchmark|heatmap|heat map|"
        r"analytics|metrics|csv|pdf|ppt|api|export|bi\b|visualization|"
        r"workers.*comp|insurance|premium|email summar|weekly snapshot|"
        r"data delivery|historical data|business case|internal review|"
        r"privacy|body blur|blurring",
    ),
    (
        "Quality, food, and product condition",
        r"quality|inspection|food|hygiene|product condition|sensitive product|"
        r"hair nets|beard nets|product damage|out of spec|controlled.environment|"
        r"emissivity|cooler|freezer|energy.*product|product.*protect|"
        r"computer vision.*defect|defect.*detect|weld|ink.*tear|paper.*defect|"
        r"qc|quality control|quality inspect|cv.*inspect|food safety|"
        r"food hygiene|sensitive.inventory",
    ),
    (
        "Adoption and integration",
        r"pilot|rollout|trial|adopt|existing cameras|camera infrastructure|"
        r"it burden|nvr|vms|stakeholder|customer support|onboarding|"
        r"standardize|scalab|budget|vendor|contract|commercial|hardware replacement|"
        r"legacy.*nvr|upgrade.*vms|enterprise.*rollout|multi.site|"
        r"cross.functional|it vetting|iot|supply chain|customs|regulation|"
        r"conversational ai|retail.*deploy|expand.*pilot|expand.*dc|"
        r"low.lift|no hardware|overlay.*camera|partner.*engage|",
    ),
]

# Everything not matched above 


def normalize_theme(label: str, description: str = "") -> str:
    combined = (label + " " + description).lower()
    for theme, pattern in THEME_PATTERNS:
        if re.search(pattern, combined):
            return theme
    return "Other / one-off"

def _overlap_norm(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    stopwords = (
        r"\b(with|and|for|the|a|an|to|of|via|using|use|track|tracking|"
        r"monitoring|management|workflow|workflows|based|based on|safety|nonsafety)\b"
    )
    text = re.sub(stopwords, " ", text)
    return re.sub(r"\s+", " ", text).strip()


STOP = {
    "the", "and", "for", "with", "use", "using", "to", "of", "on", "via", "by",
    "a", "an", "in", "at", "from", "into", "through", "across", "or", "based",
    "data", "tracking", "monitoring", "management", "workflow", "workflows",
    "analytics", "reporting", "detection", "review", "support", "improve",
    "improving", "reduce", "drive", "driving", "monitor",
}


def support_ratio(label: str, quotes: str, description: str) -> float:
    words = re.sub(r"[^a-z0-9\s]", " ", label.lower()).split()
    words = [w for w in words if len(w) > 3 and w not in STOP]
    if not words:
        return np.nan
    corpus = (quotes + " " + description).lower()
    present = sum(1 for w in set(words) if w in corpus)
    return present / len(set(words))


def confidence_score(evidence_count: int, sratio: float,
                     all_voxel: bool, any_voxel: bool) -> float:
    a = min(evidence_count / 5, 1.0)
    b = sratio if not np.isnan(sratio) else 0.0
    c = 0.0 if all_voxel else (0.5 if any_voxel else 1.0)
    return round(0.3 * a + 0.4 * b + 0.3 * c, 3)


def main() -> None:
    if not os.path.isdir(BASE):
        raise FileNotFoundError(
            f"Data folder not found: {os.path.realpath(BASE)}\n"
            "analysis.py must live inside analytics_submission/, "
            "with safety-nonsafety/ one level up (the standard repo layout)."
        )

    rows = []
    for fp in glob.glob(os.path.join(BASE, "*.json")):
        with open(fp) as f:
            doc = json.load(f)

        call_id = os.path.basename(fp).replace(".json", "")
        year = None
        try:
            year = int(doc.get("start_time", "")[:4])
        except (ValueError, TypeError):
            pass

        for bucket in ["safety_use_cases", "nonsafety_use_cases"]:
            for uc in doc.get("extraction", {}).get(bucket, []):
                evidence = uc.get("evidence", [])
                speakers = [e.get("speaker", "") for e in evidence]
                any_voxel = any("voxelai.com" in s for s in speakers)
                all_voxel = bool(speakers) and all(
                    "voxelai.com" in s for s in speakers
                )
                rows.append(
                    {
                        "call_id": call_id,
                        "meeting_title": doc.get("meeting_title"),
                        "start_time": doc.get("start_time"),
                        "year": year,
                        "bucket": bucket.replace("_use_cases", ""),
                        "label": uc.get("label", "").strip(),
                        "description": uc.get("description", "").strip(),
                        "evidence_count": len(evidence),
                        "any_voxel_speaker": any_voxel,
                        "all_voxel_speakers": all_voxel,
                        "quotes": " || ".join(
                            x.get("quote", "").strip() for x in evidence
                        ),
                    }
                )

    df = pd.DataFrame(rows)
    nonsafety = df[df["bucket"] == "nonsafety"].copy()

    # Theme
    nonsafety["normalized_theme"] = nonsafety.apply(
        lambda r: normalize_theme(r["label"], r["description"]), axis=1
    )

    # Overlap detection
    overlap = set()
    for call_id, grp in df.groupby("call_id"):
        safety_labels = grp[grp["bucket"] == "safety"]["label"].tolist()
        nonsafety_labels = grp[grp["bucket"] == "nonsafety"]["label"].tolist()
        for s in safety_labels:
            s_tokens = set(_overlap_norm(s).split())
            if not s_tokens:
                continue
            for n in nonsafety_labels:
                n_tokens = set(_overlap_norm(n).split())
                if not n_tokens:
                    continue
                jaccard = len(s_tokens & n_tokens) / len(s_tokens | n_tokens)
                if jaccard >= 0.5:
                    overlap.add((call_id, n))

    nonsafety["overlaps_safety_bucket"] = nonsafety.apply(
        lambda r: (r["call_id"], r["label"]) in overlap, axis=1
    )

    # Support ratio
    nonsafety["support_ratio"] = nonsafety.apply(
        lambda r: support_ratio(r["label"], r["quotes"], r["description"]), axis=1
    )

    # Confidence score
    nonsafety["confidence_score"] = nonsafety.apply(
        lambda r: confidence_score(
            r["evidence_count"],
            r["support_ratio"],
            r["all_voxel_speakers"],
            r["any_voxel_speaker"],
        ),
        axis=1,
    )

    out_path = os.path.join(_SCRIPT_DIR, "cleaned_nonsafety_view.csv")
    nonsafety.to_csv(out_path, index=False)

    _print_summary(df, nonsafety, out_path)


def _print_summary(df: pd.DataFrame, ns: pd.DataFrame, out_path: str) -> None:
    total_calls = df["call_id"].nunique()
    calls_with_ns = ns["call_id"].nunique()
    all_voxel_n = ns["all_voxel_speakers"].sum()
    no_voxel_n = (~ns["any_voxel_speaker"]).sum()
    mixed_n = len(ns) - all_voxel_n - no_voxel_n

    print("=" * 60)
    print("VOXEL CALL DATASET — NON-SAFETY OPPORTUNITY ANALYSIS")
    print("=" * 60)
    print(f"\nCalls in dataset:              {total_calls}")
    print(f"Calls with ≥1 nonsafety row:   {calls_with_ns}")
    print(f"Total nonsafety rows:          {len(ns)}")
    print(f"Unique labels:                 {ns['label'].nunique()}")
    singletons = (ns["label"].value_counts() == 1).sum()
    print(f"Labels appearing once only:    {singletons} ({singletons/ns['label'].nunique()*100:.0f}%)")

    print("\n--- Speaker attribution ---")
    print(f"All-Voxel evidence (supply-side):  {all_voxel_n} rows ({all_voxel_n/len(ns)*100:.0f}%)")
    print(f"Mixed speaker:                     {mixed_n} rows ({mixed_n/len(ns)*100:.0f}%)")
    print(f"Customer-only (demand signal):     {no_voxel_n} rows ({no_voxel_n/len(ns)*100:.0f}%)")

    print("\n--- Theme distribution (all rows) ---")
    for theme, n in ns["normalized_theme"].value_counts().items():
        print(f"  {theme:<40} {n:>3}")

    print("\n--- Theme distribution (customer-voice only) ---")
    cv = ns[~ns["any_voxel_speaker"]]
    for theme, n in cv["normalized_theme"].value_counts().items():
        print(f"  {theme:<40} {n:>3}")

    print("\n--- Year-over-year theme trends ---")
    # Only core 3 opportunity themes for clarity
    core = ["Operational flow and productivity",
            "Security, LP, and access control",
            "Workflow and action management"]
    core_ns = ns[ns["normalized_theme"].isin(core)]
    pivot = (
        core_ns.groupby(["year", "normalized_theme"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=core, fill_value=0)
    )
    print(pivot.to_string())

    print("\n--- Security/LP trend (fastest-growing theme) ---")
    sec = ns[ns["normalized_theme"] == "Security, LP, and access control"]
    print(sec["year"].value_counts().sort_index().to_string())

    print("\n--- Top 10 highest-confidence rows (core themes only) ---")
    top = (
        ns[ns["normalized_theme"].isin(core)]
        .sort_values("confidence_score", ascending=False)
        .head(10)
    )
    for _, row in top.iterrows():
        src = ("customer" if not row["any_voxel_speaker"]
               else ("mixed" if not row["all_voxel_speakers"] else "voxel-only"))
        print(f"  [{row['confidence_score']:.2f} | {src:11s}] {row['label'][:65]}")

    print("\n--- Data quality flags ---")
    weak = (ns["support_ratio"] < 0.5).sum()
    thin = (ns["evidence_count"] <= 2).sum()
    overlap_n = ns["overlaps_safety_bucket"].sum()
    print(f"  Weak lexical support (<50%):          {weak}")
    print(f"  Thin evidence (≤2 quotes):            {thin}")
    print(f"  Overlaps safety bucket (Jaccard≥0.5): {overlap_n}")
    print(f"  All-Voxel speakers (supply-side):     {all_voxel_n}")
    print(f"  'Other / one-off' rows:               {(ns['normalized_theme']=='Other / one-off').sum()}")

    print(f"\nOutput: {out_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
