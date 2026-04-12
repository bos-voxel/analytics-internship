#!/usr/bin/env python3
"""Build a cleaned view of the Voxel take-home dataset.

The goal is not perfect taxonomy coverage; it is to make the extractor output
readable enough for a reviewer to distinguish:
1. recurring customer problems,
2. adjacent product/workflow requests, and
3. obvious commercial/admin noise.
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "safety-nonsafety"
OUTPUT_DIR = REPO_ROOT / "outputs"

CALL_CONTEXT_PATTERNS = (
    "training",
    "demo",
    "intro",
    "introduction",
    "value presentation",
    "pilot discussion",
    "monthly",
    "sync",
    "check-in",
    "check in",
    "follow up",
    "deployment",
    "deep dive",
    "overview",
)

# Manual overrides for labels that are too weird or too ambiguous for simple
# keyword rules.
LABEL_OVERRIDES = {
    "Food safety and controlled-environment compliance monitoring": (
        "quality_compliance",
        "customer_problem",
    ),
    "Shrink/loss prevention from mishandling impacts": (
        "security_loss_liability",
        "customer_problem",
    ),
    "Shrink reduction via service alerts in high-risk aisles": (
        "security_loss_liability",
        "customer_problem",
    ),
    "Customer service alerts at fabric cutting and service areas": (
        "operations_monitoring",
        "customer_problem",
    ),
    "Merchandising analytics: dwell/end-cap engagement": ("other", "customer_problem"),
    "Open door monitoring for security": ("security_loss_liability", "customer_problem"),
    "Near-miss and property damage data for AP claims/investigations": (
        "security_loss_liability",
        "customer_problem",
    ),
    "Product damage tracking": ("security_loss_liability", "customer_problem"),
    "Machine shutdown use case (operations)": ("operations_monitoring", "adjacent_feature_request"),
    "Heat maps to identify operational bottlenecks and movement patterns": (
        "operations_monitoring",
        "adjacent_feature_request",
    ),
    "Track and find completed/in-progress actions across Wilmington": (
        "workflow_reporting",
        "adjacent_feature_request",
    ),
    "Automated weekly snapshots and data delivery": (
        "workflow_reporting",
        "adjacent_feature_request",
    ),
    "Link incident logs to camera footage for leader review": (
        "workflow_reporting",
        "adjacent_feature_request",
    ),
    "Hot desk booking and seat allocation": ("commercial_admin_noise", "out_of_scope_noise"),
    "Attendance visibility and office usage analytics": ("commercial_admin_noise", "out_of_scope_noise"),
    "Contract renewal language clarification": ("commercial_admin_noise", "deployment_or_buying_process"),
    "Update contracts to reflect new leadership and stakeholders": (
        "commercial_admin_noise",
        "deployment_or_buying_process",
    ),
    "Longer-term commercial options": ("commercial_admin_noise", "deployment_or_buying_process"),
    "Timing follow-up around internal planning": (
        "commercial_admin_noise",
        "deployment_or_buying_process",
    ),
    "Getting sites onto the same schedule": ("commercial_admin_noise", "deployment_or_buying_process"),
    "Ongoing partnership and customer success support": (
        "platform_rollout",
        "deployment_or_buying_process",
    ),
    "Run a trial before broader rollout": ("platform_rollout", "deployment_or_buying_process"),
    "Paid pilot to validate Voxel with an existing camera environment": (
        "platform_rollout",
        "deployment_or_buying_process",
    ),
    "Pilot Voxel on an existing fixed-camera area": (
        "platform_rollout",
        "deployment_or_buying_process",
    ),
    "Planning for multi-site rollout requirements": (
        "platform_rollout",
        "deployment_or_buying_process",
    ),
    "Cross-functional IT vetting and stakeholder alignment for adoption": (
        "platform_rollout",
        "deployment_or_buying_process",
    ),
    "Cost-sensitive vendor evaluation (incl. Falcon Peak Vision)": (
        "platform_rollout",
        "deployment_or_buying_process",
    ),
    "Select scalable, multi-domain solutions within budget constraints": (
        "platform_rollout",
        "deployment_or_buying_process",
    ),
    "Implementing VelocityEHS system": ("commercial_admin_noise", "out_of_scope_noise"),
    "Conversational AI overlay for customs platform": (
        "commercial_admin_noise",
        "out_of_scope_noise",
    ),
    "Automated global regulation monitoring for customs services": (
        "commercial_admin_noise",
        "out_of_scope_noise",
    ),
    "IoT devices for the general supply chain": (
        "commercial_admin_noise",
        "out_of_scope_noise",
    ),
    "Drone-based remote inspection and auditing": (
        "commercial_admin_noise",
        "out_of_scope_noise",
    ),
    "Per-user language localization to Spanish": (
        "platform_rollout",
        "adjacent_feature_request",
    ),
    "Advance notification of platform/UI changes": (
        "platform_rollout",
        "adjacent_feature_request",
    ),
}

FAMILY_LABELS = {
    "operations_monitoring": "Operations monitoring & flow",
    "security_loss_liability": "Security, shrink & liability",
    "quality_compliance": "Quality, food safety & compliance",
    "workflow_reporting": "Workflow, reporting & adoption",
    "platform_rollout": "Platform rollout & integration",
    "commercial_admin_noise": "Commercial / admin noise",
    "other": "Other / unclear",
}


def contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword in text for keyword in keywords)


def normalize_family(label: str, description: str) -> tuple[str, str]:
    if label in LABEL_OVERRIDES:
        return LABEL_OVERRIDES[label]

    text = f"{label} {description}".lower()

    workflow_keywords = (
        "actions workflow",
        "assigned action",
        "assign and track",
        "assign incidents",
        "board",
        "dashboard",
        "report",
        "reporting",
        "export",
        "api",
        "integration",
        "email",
        "summary",
        "subscription",
        "usage analytics",
        "adoption",
        "leaderboard",
        "gamification",
        "marker",
        "roi",
        "heatmap",
        "heat map",
        "role-based",
        "workflow",
        "coaching",
        "training",
        "follow-up",
        "follow up",
        "accountability",
        "due date",
        "benchmarking",
        "drill-down",
        "drill down",
        "notifications",
        "reminder",
        "deep links",
    )
    if contains_any(text, workflow_keywords):
        return ("workflow_reporting", "adjacent_feature_request")

    operations_keywords = (
        "open door",
        "door open",
        "door duration",
        "dock door",
        "parking duration",
        "dwell",
        "congestion",
        "jam",
        "obstruction",
        "anomaly",
        "turnaround",
        "detention",
        "idle",
        "idling",
        "operational",
        "productivity",
        "downtime",
        "pallet",
        "machine shutdown",
        "truck wash",
        "aisle flow",
        "late-status",
        "late status",
        "camera monitoring to save staff time",
        "wearable device",
        "no-parking",
        "no parking zone",
        "dock plate",
        "fork truck",
        "stop-at-intersection",
        "stop at intersection",
        "manual observations",
        "manual video review",
        "equipment issue",
        "maintenance window suppression",
        "early issue detection",
        "operations analytics",
        "operational efficiency",
        "efficiency gains",
        "flow",
        "parking",
    )
    if contains_any(text, operations_keywords):
        return ("operations_monitoring", "customer_problem")

    security_keywords = (
        "security",
        "shrink",
        "theft",
        "claims",
        "liability",
        "after-hours",
        "after hours",
        "restricted",
        "intrusion",
        "license plate",
        "exoneration",
        "property damage",
        "damage detection",
        "perimeter",
        "yard gate",
        "tampering",
        "loss prevention",
        "customer-incident evidence",
        "customer incident",
        "breach",
        "driver behavior",
    )
    if contains_any(text, security_keywords):
        return ("security_loss_liability", "customer_problem")

    quality_keywords = (
        "food safety",
        "food hygiene",
        "hair net",
        "beard net",
        "quality inspection",
        "quality control",
        "product condition",
        "controlled-environment",
        "controlled environment",
        "sensitive product",
        "sensitive-inventory",
        "sensitive inventory",
        "cooler/freezer",
        "cold storage",
        "product protection",
    )
    if contains_any(text, quality_keywords):
        return ("quality_compliance", "customer_problem")

    rollout_keywords = (
        "existing camera",
        "camera infrastructure",
        "camera coverage",
        "blind spot",
        "it burden",
        "it onboarding",
        "legacy nvr",
        "legacy vms",
        "support",
        "false positives",
        "false positive",
        "false negative",
        "precision",
        "accuracy",
        "pilot",
        "rollout",
        "business case",
        "privacy",
    )
    if contains_any(text, rollout_keywords):
        return ("platform_rollout", "deployment_or_buying_process")

    commercial_keywords = (
        "commercial",
        "contract",
        "pricing",
        "billing",
        "renewal",
        "stakeholder",
    )
    if contains_any(text, commercial_keywords):
        return ("commercial_admin_noise", "deployment_or_buying_process")

    return ("other", "unclear")


def looks_like_non_customer_call(title: str) -> bool:
    return contains_any(title.lower(), CALL_CONTEXT_PATTERNS)


def should_flag_safety_term_in_nonsafety(label: str, bucket: str) -> bool:
    if bucket != "nonsafety":
        return False
    safety_terms = (
        "safety",
        "ergonomic",
        "ppe",
        "injury",
        "forklift stop-at-intersection",
        "trailer pull-away",
        "no-pedestrian",
    )
    return contains_any(label.lower(), safety_terms)


def load_records() -> list[dict[str, str]]:
    records = []
    for path in sorted(DATA_DIR.glob("*.json")):
        payload = json.loads(path.read_text())
        extraction = payload["extraction"]
        for bucket_key, bucket_name in (
            ("safety_use_cases", "safety"),
            ("nonsafety_use_cases", "nonsafety"),
        ):
            for item in extraction.get(bucket_key, []) or []:
                evidence = item.get("evidence", [])
                records.append(
                    {
                        "file": path.name,
                        "meeting_title": payload.get("meeting_title", ""),
                        "start_time": payload.get("start_time", ""),
                        "bucket": bucket_name,
                        "label": item.get("label", "").strip(),
                        "description": item.get("description", "").strip(),
                        "evidence_quote_1": evidence[0].get("quote", "").strip() if len(evidence) > 0 else "",
                        "evidence_quote_2": evidence[1].get("quote", "").strip() if len(evidence) > 1 else "",
                    }
                )
    return records


def add_quality_flags(records: list[dict[str, str]]) -> None:
    labels_by_call_and_bucket: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in records:
        labels_by_call_and_bucket[(row["file"], row["bucket"])].add(row["label"])

    for row in records:
        family_key, signal_type = normalize_family(row["label"], row["description"])
        flags = []

        other_bucket = "safety" if row["bucket"] == "nonsafety" else "nonsafety"
        if row["label"] in labels_by_call_and_bucket[(row["file"], other_bucket)]:
            flags.append("cross_bucket_duplicate")
        if looks_like_non_customer_call(row["meeting_title"]):
            flags.append("non_customer_call_context")
        if signal_type != "customer_problem":
            flags.append("not_a_clean_customer_problem")
        if signal_type == "out_of_scope_noise":
            flags.append("out_of_scope_or_noise")
        if should_flag_safety_term_in_nonsafety(row["label"], row["bucket"]):
            flags.append("safety_term_in_nonsafety_bucket")
        if re.search(r"\b(could|consider|explore|looking at|trial|pilot)\b", row["description"].lower()):
            flags.append("speculative_or_early_stage")

        row["normalized_family_key"] = family_key
        row["normalized_family"] = FAMILY_LABELS[family_key]
        row["signal_type"] = signal_type
        row["quality_flags"] = "|".join(flags)


def write_normalized_records(records: list[dict[str, str]]) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / "normalized_use_cases.csv"
    fieldnames = [
        "file",
        "meeting_title",
        "start_time",
        "bucket",
        "label",
        "description",
        "normalized_family",
        "signal_type",
        "quality_flags",
        "evidence_quote_1",
        "evidence_quote_2",
    ]
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in records:
            writer.writerow({field: row[field] for field in fieldnames})


def write_summary(records: list[dict[str, str]]) -> None:
    path = OUTPUT_DIR / "summary_by_family.csv"
    nonsafety_rows = [row for row in records if row["bucket"] == "nonsafety"]

    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in nonsafety_rows:
        grouped[(row["normalized_family"], row["signal_type"])].append(row)

    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "normalized_family",
                "signal_type",
                "nonsafety_rows",
                "calls",
                "unique_labels",
                "example_labels",
            ]
        )
        for (family, signal_type), rows in sorted(
            grouped.items(),
            key=lambda item: (len(item[1]), len({row["file"] for row in item[1]})),
            reverse=True,
        ):
            label_counts = Counter(row["label"] for row in rows)
            example_labels = "; ".join(label for label, _ in label_counts.most_common(5))
            writer.writerow(
                [
                    family,
                    signal_type,
                    len(rows),
                    len({row["file"] for row in rows}),
                    len({row["label"] for row in rows}),
                    example_labels,
                ]
            )


def write_quality_summary(records: list[dict[str, str]]) -> None:
    path = OUTPUT_DIR / "quality_summary.md"
    total_files = len(list(DATA_DIR.glob("*.json")))
    nonsafety_rows = [row for row in records if row["bucket"] == "nonsafety"]
    safety_rows = [row for row in records if row["bucket"] == "safety"]

    def count_calls(rows: list[dict[str, str]]) -> int:
        return len({row["file"] for row in rows})

    lines = []
    lines.append("# Quality Summary")
    lines.append("")
    lines.append(f"- Call files: {total_files}")
    lines.append(f"- Calls with at least one extracted use case: {count_calls(records)}")
    lines.append(f"- Safety use cases: {len(safety_rows)} across {len({row['label'] for row in safety_rows})} unique labels")
    lines.append(
        f"- Nonsafety use cases: {len(nonsafety_rows)} across {len({row['label'] for row in nonsafety_rows})} unique labels"
    )

    overlap_calls = {
        row["file"] for row in records if "cross_bucket_duplicate" in row["quality_flags"].split("|")
    }
    nonsafety_flagged_context = [
        row for row in nonsafety_rows if "non_customer_call_context" in row["quality_flags"].split("|")
    ]
    nonsafety_not_clean = [
        row for row in nonsafety_rows if "not_a_clean_customer_problem" in row["quality_flags"].split("|")
    ]
    nonsafety_noise = [
        row for row in nonsafety_rows if "out_of_scope_or_noise" in row["quality_flags"].split("|")
    ]
    safety_terms = [
        row for row in nonsafety_rows if "safety_term_in_nonsafety_bucket" in row["quality_flags"].split("|")
    ]

    lines.append(
        f"- Calls with exact same label in both safety and nonsafety buckets: {len(overlap_calls)}"
    )
    lines.append(
        f"- Nonsafety rows from titles that look like training/demo/sync/deployment contexts: {len(nonsafety_flagged_context)}"
    )
    lines.append(
        f"- Nonsafety rows that are not clean customer problems (feature requests, rollout, or noise): {len(nonsafety_not_clean)}"
    )
    lines.append(f"- Nonsafety rows marked out-of-scope noise: {len(nonsafety_noise)}")
    lines.append(f"- Nonsafety rows that still contain safety language: {len(safety_terms)}")
    lines.append("")
    lines.append("## Nonsafety rows by normalized family")
    lines.append("")

    family_counter = Counter(row["normalized_family"] for row in nonsafety_rows)
    for family, count in family_counter.most_common():
        calls = len({row["file"] for row in nonsafety_rows if row["normalized_family"] == family})
        lines.append(f"- {family}: {count} rows across {calls} calls")

    lines.append("")
    lines.append("## Example noisy labels")
    lines.append("")
    noisy_examples = []
    for row in nonsafety_rows:
        if row["signal_type"] in {"out_of_scope_noise", "deployment_or_buying_process"}:
            noisy_examples.append((row["label"], row["meeting_title"]))
    for label, title in noisy_examples[:10]:
        lines.append(f"- {label} ({title})")

    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    records = load_records()
    add_quality_flags(records)
    write_normalized_records(records)
    write_summary(records)
    write_quality_summary(records)


if __name__ == "__main__":
    main()
