#!/usr/bin/env python3
"""Flatten Voxel take-home JSON files into an analysis-ready use-case table."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path


DATA_DIR = Path("safety-nonsafety")
OUT_PATH = Path("normalized_use_cases.csv")
SUMMARY_OUT_PATH = Path("taxonomy_summary.csv")
QUALITY_ISSUES_OUT_PATH = Path("quality_issues.csv")
QUALITY_SUMMARY_OUT_PATH = Path("quality_issue_summary.csv")

BUCKETS = ("safety_use_cases", "nonsafety_use_cases")
VOXEL_EMAIL_DOMAIN = "@voxelai.com"

CATEGORY_RULES = (
    (
        "workflow/action management",
        (
            "action",
            "accountability",
            "assigned",
            "assignment",
            "coaching",
            "corrective",
            "due date",
            "follow-up",
            "leaderboard",
            "reminder",
            "training",
            "workflow",
        ),
    ),
    (
        "reporting/analytics/visibility",
        (
            "analytics",
            "benchmark",
            "board",
            "business case",
            "dashboard",
            "data visualization",
            "executive",
            "export",
            "heat map",
            "heatmap",
            "historical data",
            "marker",
            "presentation",
            "report",
            "roi",
            "stakeholder",
            "subscription",
            "trend",
            "usage",
            "visibility",
        ),
    ),
    (
        "door/dock/yard operations",
        (
            "aisle flow",
            "charger",
            "congestion",
            "dock",
            "door",
            "dwell",
            "idling",
            "loading",
            "no-idling",
            "open cooler",
            "open dock",
            "open door",
            "parking duration",
            "traffic",
            "truck",
            "yard",
        ),
    ),
    (
        "asset/equipment/property damage",
        (
            "asset",
            "condition monitoring",
            "damage",
            "equipment",
            "infrastructure",
            "jam",
            "machine shutdown",
            "material",
            "obstruction",
            "pallet",
            "product damage",
            "repair",
            "racking",
        ),
    ),
    (
        "security/loss prevention",
        (
            "after-hours",
            "area control",
            "fence",
            "intrusion",
            "loss prevention",
            "perimeter",
            "register",
            "restricted access",
            "restricted area",
            "security",
            "shrink",
            "theft",
            "unauthorized",
        ),
    ),
    (
        "productivity/throughput",
        (
            "attendance",
            "bottleneck",
            "downtime",
            "efficiency",
            "hot desk",
            "human observation",
            "lean",
            "office usage",
            "productivity",
            "seat allocation",
            "staffing",
            "throughput",
        ),
    ),
    (
        "insurance/compliance/claims",
        (
            "claim",
            "compliance",
            "controlled-environment",
            "fine",
            "food safety",
            "insurance",
            "liability",
            "premium",
            "workers comp",
        ),
    ),
    (
        "core safety detection",
        (
            "bend",
            "cell phone",
            "collision",
            "ergonomic",
            "exit",
            "fall",
            "forklift",
            "hazard",
            "height",
            "injury",
            "loto",
            "no-ped",
            "pedestrian",
            "pit",
            "ppe",
            "proximity",
            "safety",
            "speeding",
            "suspended load",
            "vest",
        ),
    ),
)

ISSUE_RULES = (
    (
        "voxel_only_evidence",
        "Evidence is only from Voxel speakers, so it may reflect a pitch/demo rather than customer demand.",
    ),
    (
        "possibly_platform_feature",
        "Label looks like a product/platform feature rather than a distinct customer use case.",
    ),
    (
        "possibly_safety_adjacent",
        "Non-safety label still uses safety language and may belong in the safety bucket or an adjacent bucket.",
    ),
    (
        "unclear/needs review",
        "Taxonomy rules could not confidently place this label; manual review is needed.",
    ),
    (
        "safety-adjacent/misclassified",
        "Non-safety extraction appears to be mainly a safety use case or misclassified safety-adjacent item.",
    ),
    (
        "possibly_admin_or_commercial_chatter",
        "Label appears to capture sales, rollout, vendor, or implementation discussion rather than a product use case.",
    ),
)

ADMIN_OR_COMMERCIAL_TERMS = (
    "business case",
    "contract",
    "customer success",
    "implementation",
    "it burden",
    "onboarding",
    "partnership",
    "pilot",
    "renewal",
    "rollout",
    "trial",
    "vendor",
)

MANUAL_REVIEW_NOTES = {
    ("unclear/needs review", "Video footage retrieval"): "Downgrade: customer mentions footage retrieval as a role/task; too thin to count as a product opportunity alone.",
    ("possibly_platform_feature", "Usage analytics to monitor and pinpoint adoption"): "Keep: customer praises usage analytics for manager adoption; platform feature, but real admin/engagement signal.",
    ("voxel_only_evidence", "Voxel-assigned actions to drive engagement and accountability"): "Downgrade: Voxel-only action workflow suggestion; possible opportunity but not proven by customer evidence.",
    ("voxel_only_evidence", "Food safety and controlled-environment compliance monitoring"): "Downgrade: Voxel-only statement; food safety/door duration is plausible but should be verified against customer quotes.",
    ("voxel_only_evidence", "Retail floor hazard detection to reduce liability exposure"): "Downgrade: Voxel-only retail liability pitch; do not count as strong customer demand.",
    ("voxel_only_evidence", "Vehicle idling monitoring (ports)"): "Downgrade: Voxel-only mention bundled with safety examples; weak evidence for idling as nonsafety opportunity.",
    ("voxel_only_evidence", "Shrink/loss prevention from mishandling impacts"): "Downgrade: Voxel-only shrink/product handling idea; plausible but unsupported by customer demand here.",
    ("voxel_only_evidence", "Reduce injury and liability costs via targeted interventions"): "Exclude: Voxel-led injury/liability framing is safety/ROI, not a distinct nonsafety use case.",
    ("possibly_platform_feature", "Merchandising analytics: dwell/end-cap engagement"): "Keep: customer-stated merchandising/dwell analytics; true non-safety opportunity, not merely a platform feature.",
    ("unclear/needs review", "Customer-incident evidence capture and faster closure"): "Keep: customer clearly links video evidence to claims cost/closure; strong adjacent opportunity.",
    ("voxel_only_evidence", "Retail front-of-store liability reduction"): "Downgrade: Voxel-only broad front-of-store liability exploration; weak signal.",
    ("voxel_only_evidence", "Supervisor accountability and action tracking in Voxel"): "Downgrade: Voxel-only action tracking pitch; platform workflow, not customer-stated opportunity.",
    ("voxel_only_evidence", "Platform adoption and usage analytics reporting"): "Downgrade: Voxel-only adoption reporting; useful internal/customer success metric, weak demand evidence.",
    ("possibly_platform_feature", "Platform adoption and usage analytics reporting"): "Downgrade: Voxel-only platform usage reporting; useful adoption metric, weak customer-demand evidence.",
    ("unclear/needs review", "Potential expansion to retail stores"): "Downgrade: customer mentions possible retail expansion; expansion context, not a specific use case.",
    ("voxel_only_evidence", "Security monitoring use cases (yard/internal)"): "Downgrade: Voxel asks for future security input; exploratory, no customer demand yet.",
    ("possibly_platform_feature", "Executive all-sites dashboard with custom date ranges for weekly leadership reporting"): "Keep: customer requests custom date ranges and weekly leadership dashboard; credible executive reporting opportunity.",
    ("voxel_only_evidence", "Report subscriptions and exports (PDF/CSV/PPT) for stakeholder sharing"): "Downgrade: Voxel-only export/subscription feature; platform capability, needs customer validation.",
    ("voxel_only_evidence", "Team engagement leaderboards and gamification"): "Downgrade: Voxel-only gamification/leaderboard feature; weak demand evidence.",
    ("voxel_only_evidence", "Assign and track actions with accountability and reporting"): "Downgrade: Voxel-only action accountability feature; do not count without customer quote.",
    ("possibly_platform_feature", "Assign and track actions with accountability and reporting"): "Downgrade: Voxel-led feature description; action workflow may matter, but this row is not customer evidence.",
    ("unclear/needs review", "Run a trial before broader rollout"): "Exclude: trial/POC discussion, not a product use case.",
    ("possibly_admin_or_commercial_chatter", "Run a trial before broader rollout"): "Exclude: customer asks about trial/POC and stakeholder buy-in; useful sales context but not a product use case.",
    ("possibly_admin_or_commercial_chatter", "Reduce implementation/training burden and false positives"): "Downgrade: customer-stated adoption/friction signal, but this is implementation quality rather than a new non-safety opportunity.",
    ("unclear/needs review", "Ongoing partnership and customer success support"): "Exclude: partnership/customer-success expectation, not a product use case.",
    ("possibly_admin_or_commercial_chatter", "Ongoing partnership and customer success support"): "Exclude: mostly partnership/customer-success expectation; not a concrete use case despite one customer quote.",
    ("unclear/needs review", "Planning for multi-site rollout requirements"): "Exclude: rollout requirement planning, not a product use case.",
    ("possibly_admin_or_commercial_chatter", "Planning for multi-site rollout requirements"): "Exclude: rollout planning and implementation scoping; commercial/operational planning, not product opportunity.",
    ("voxel_only_evidence", "Per-user language localization to Spanish"): "Exclude: Voxel-only Spanish localization release note; product feature, not use case/opportunity.",
    ("voxel_only_evidence", "Reduce shrink by detecting product damage from PIT impacts"): "Downgrade: Voxel-only product damage/shrink idea; plausible adjacent opportunity but weak evidence.",
    ("possibly_platform_feature", "Attendance visibility and office usage analytics"): "Exclude: customer explicitly says leadership likely does not need attendance tracking; label overstates demand.",
    ("possibly_platform_feature", "PIT parking duration and dwell-time analytics for operational flow"): "Downgrade: operational flow/dwell-time is plausible, but evidence is mostly Voxel suggestion with minimal customer signal.",
    ("possibly_platform_feature", "Cross‑site safety analytics and benchmarking"): "Downgrade: safety benchmarking/dashboard; platform feature and safety-adjacent, not pure nonsafety.",
    ("possibly_platform_feature", "Safety performance analytics, gamification, and automated reporting"): "Downgrade: broad reporting/gamification idea, but evidence is mixed and partly generic product capability.",
    ("possibly_platform_feature", "Clarify workflow for rejected assigned actions and reassignment"): "Keep: customer asks about rejected action workflow; real workflow/product gap, though not a market opportunity alone.",
    ("unclear/needs review", "Validate detection accuracy/precision and false positive/negative thresholds in dense production cells"): "Keep: customer asks for precision/false-positive validation; important trust/workflow issue for extraction quality and deployment.",
    ("possibly_platform_feature", "Forklift stop-at-intersection compliance tracking and analytics"): "Downgrade: forklift stop compliance is core safety; analytics wording caused nonsafety/platform classification.",
    ("possibly_admin_or_commercial_chatter", "Build business case and drive cultural/retention benefits with Voxel"): "Downgrade: possible business-case/ROI signal, but evidence is vague and not a specific product use case.",
    ("possibly_admin_or_commercial_chatter", "Business case support for internal stakeholders"): "Downgrade: useful GTM enablement need; evidence supports reporting/business-case support more than a standalone use case.",
    ("unclear/needs review", "Paid pilot to validate Voxel with an existing camera environment"): "Exclude: paid pilot validation; sales process, not use case.",
    ("possibly_admin_or_commercial_chatter", "Paid pilot to validate Voxel with an existing camera environment"): "Exclude: pilot validation request; sales process signal, not a use case.",
    ("possibly_admin_or_commercial_chatter", "Simple integration with an existing camera platform and IT onboarding"): "Exclude: Voxel-led integration/onboarding description; not customer demand for a non-safety use case.",
    ("possibly_platform_feature", "Integration with incident-management and reporting systems"): "Keep: customer-stated integration need with incident management/reporting systems; credible workflow opportunity.",
    ("possibly_platform_feature", "Role‑based boards and dashboard customization for MODs"): "Keep: role-based boards for MODs is customer-relevant dashboard customization; platform feature but supported.",
    ("safety-adjacent/misclassified", "High‑accuracy alerting and broad hazard detection coverage"): "Downgrade: strong customer signal on accuracy/false positives, but this is product trust/quality rather than a non-safety opportunity.",
    ("possibly_platform_feature", "Action workflow and accountability tracking"): "Keep: customer describes action/accountability process around alerts; real workflow need, safety-adjacent.",
    ("possibly_platform_feature", "Automated reporting and notifications"): "Downgrade: automated reports/notifications are plausible, but evidence sounds generic and needs stronger customer support.",
    ("safety-adjacent/misclassified", "Accelerate incident investigations with timestamps"): "Downgrade: useful investigation workflow but evidence is Voxel-only; do not treat as proven customer demand.",
    ("unclear/needs review", "Protect privacy via body blurring to support wider use"): "Downgrade: Voxel-only privacy/body-blurring feature; relevant enabler but not customer-stated demand.",
    ("safety-adjacent/misclassified", "Gamify adoption and safety behaviors"): "Downgrade: adoption/gamification idea tied to safety behaviors; safety-adjacent, not pure non-safety.",
    ("unclear/needs review", "Noise reduction via selective use case scoping"): "Keep: customer expresses alert-noise prioritization pain; valid workflow quality issue and product improvement signal.",
    ("possibly_admin_or_commercial_chatter", "Enterprise-scale rollout across DCs and storefronts"): "Exclude: Voxel-led rollout anecdote; expansion signal only, not a specific opportunity.",
    ("safety-adjacent/misclassified", "Tune no-pedestrian zone detection to reduce alert noise"): "Downgrade: configuration/noise reduction for a safety detection; extraction should stay safety/workflow, not nonsafety.",
    ("safety-adjacent/misclassified", "Identity resolution for incident investigations (facial recognition request)"): "Keep: customer-stated incident investigation/identity-resolution pain; non-safety adjacent but has privacy/feasibility risk.",
    ("safety-adjacent/misclassified", "Upgrade legacy NVR/VMS with AI capabilities"): "Keep: customer-stated desire to modernize legacy NVR/VMS with AI; valid adjacent platform opportunity.",
    ("possibly_admin_or_commercial_chatter", "Pilot Voxel on an existing fixed-camera area"): "Downgrade: customer supports a test area with existing cameras; keep only as deployment feasibility context.",
    ("possibly_admin_or_commercial_chatter", "Sensitive-inventory monitoring pilot"): "Downgrade: possible maintenance-related opportunity, but evidence is Voxel-only and too vague to classify.",
    ("possibly_admin_or_commercial_chatter", "Integrate with existing cameras and minimize IT burden"): "Downgrade: real implementation concern about existing cameras/IT burden; not a product opportunity by itself.",
    ("possibly_admin_or_commercial_chatter", "Cost-sensitive vendor evaluation (incl. Falcon Peak Vision)"): "Exclude: vendor/cost evaluation; important sales risk but not a use case.",
    ("possibly_admin_or_commercial_chatter", "Pilot KPI tracking and weekly reviews"): "Downgrade: customer asks for KPI tracking; adjacent reporting workflow, but tied to pilot management.",
    ("possibly_admin_or_commercial_chatter", "Trial validation of detection and workflow integration"): "Downgrade: Voxel-only validation/workflow discussion; useful review criterion, not demand evidence.",
    ("possibly_admin_or_commercial_chatter", "Update contracts to reflect new leadership and stakeholders"): "Exclude: contract/admin discussion; not a use case.",
    ("possibly_admin_or_commercial_chatter", "Contract renewal language clarification"): "Exclude: renewal language/legal-commercial clarification; not a use case.",
    ("possibly_admin_or_commercial_chatter", "Increase camera coverage for monitoring and business case"): "Downgrade: camera coverage is an enabling requirement; may support monitoring, but label overstates business case.",
    ("possibly_admin_or_commercial_chatter", "Monitor progress and impact of pilots/program changes"): "Keep: customer asks whether Voxel can monitor pilot/program progress; adjacent analytics use case, though phrased as exploratory.",
}


def clean_text(value: object) -> str:
    """Normalize whitespace for CSV readability."""
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def speaker_type(speaker: str) -> str:
    speaker = speaker.lower()
    if not speaker:
        return "unknown"
    if VOXEL_EMAIL_DOMAIN in speaker:
        return "voxel"
    return "customer"


def evidence_summary(evidence: list[dict]) -> tuple[int, int, int, str, str, str]:
    quotes = []
    speakers = []
    timestamps = []
    speaker_types = []

    for item in evidence:
        quote = clean_text(item.get("quote"))
        speaker = clean_text(item.get("speaker"))
        timestamp = clean_text(item.get("timestamp"))

        if quote:
            quotes.append(quote)
        if speaker:
            speakers.append(speaker)
            speaker_types.append(speaker_type(speaker))
        else:
            speaker_types.append("unknown")
        if timestamp:
            timestamps.append(timestamp)

    voxel_quote_count = speaker_types.count("voxel")
    customer_quote_count = speaker_types.count("customer")

    return (
        len(evidence),
        voxel_quote_count,
        customer_quote_count,
        " | ".join(quotes),
        " | ".join(speakers),
        " | ".join(timestamps),
    )


def quality_flags(bucket: str, label: str, evidence_count: int, customer_quote_count: int) -> str:
    flags = []
    label_lower = label.lower()

    if evidence_count == 0:
        flags.append("no_evidence")
    if evidence_count > 0 and customer_quote_count == 0:
        flags.append("voxel_only_evidence")
    if bucket == "nonsafety_use_cases" and any(
        term in label_lower
        for term in ("safety", "hazard", "injury", "ergonomic", "ppe", "coaching")
    ):
        flags.append("possibly_safety_adjacent")
    if any(term in label_lower for term in ("workflow", "dashboard", "reporting", "analytics")):
        flags.append("possibly_platform_feature")
    if bucket == "nonsafety_use_cases" and any(
        term in label_lower for term in ADMIN_OR_COMMERCIAL_TERMS
    ):
        flags.append("possibly_admin_or_commercial_chatter")

    return ";".join(flags)


def normalize_category(bucket: str, label: str, description: str) -> tuple[str, str]:
    text = f"{label} {description}".lower()
    matches = []

    for rule_index, (category, keywords) in enumerate(CATEGORY_RULES):
        if bucket == "nonsafety_use_cases" and category == "core safety detection":
            continue
        score = sum(1 for keyword in keywords if keyword in text)
        if score:
            matches.append((score, -rule_index, category))

    if not matches:
        core_keywords = dict(CATEGORY_RULES)["core safety detection"]
        core_score = sum(1 for keyword in core_keywords if keyword in text)
        if bucket == "nonsafety_use_cases" and core_score:
            return ("safety-adjacent/misclassified", "low")
        return ("unclear/needs review", "low")

    matches.sort(reverse=True)
    top_score, _, top_category = matches[0]

    if top_score >= 3:
        return (top_category, "high")
    if top_score >= 2:
        return (top_category, "medium")
    return (top_category, "low")


def flatten_use_cases() -> list[dict[str, object]]:
    rows = []

    for path in sorted(DATA_DIR.glob("*.json")):
        with path.open(encoding="utf-8") as f:
            meeting = json.load(f)

        extraction = meeting.get("extraction", {})
        for bucket in BUCKETS:
            for idx, use_case in enumerate(extraction.get(bucket) or [], start=1):
                evidence = use_case.get("evidence") or []
                (
                    evidence_count,
                    voxel_quote_count,
                    customer_quote_count,
                    evidence_quotes,
                    evidence_speakers,
                    evidence_timestamps,
                ) = evidence_summary(evidence)

                label = clean_text(use_case.get("label"))
                description = clean_text(use_case.get("description"))
                normalized_category, confidence = normalize_category(
                    bucket, label, description
                )

                rows.append(
                    {
                        "file_id": path.stem,
                        "source_file": str(path),
                        "meeting_title": clean_text(meeting.get("meeting_title")),
                        "start_time": clean_text(meeting.get("start_time")),
                        "bucket": bucket,
                        "use_case_index": idx,
                        "original_label": label,
                        "description": description,
                        "evidence_count": evidence_count,
                        "voxel_quote_count": voxel_quote_count,
                        "customer_quote_count": customer_quote_count,
                        "evidence_speakers": evidence_speakers,
                        "evidence_timestamps": evidence_timestamps,
                        "evidence_quotes": evidence_quotes,
                        "normalized_category": normalized_category,
                        "confidence": confidence,
                        "quality_flags": quality_flags(
                            bucket, label, evidence_count, customer_quote_count
                        ),
                        "review_notes": "",
                    }
                )

    return rows


def write_csv(rows: list[dict[str, object]]) -> None:
    fieldnames = [
        "file_id",
        "source_file",
        "meeting_title",
        "start_time",
        "bucket",
        "use_case_index",
        "original_label",
        "description",
        "evidence_count",
        "voxel_quote_count",
        "customer_quote_count",
        "evidence_speakers",
        "evidence_timestamps",
        "evidence_quotes",
        "normalized_category",
        "confidence",
        "quality_flags",
        "review_notes",
    ]

    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_taxonomy_summary(rows: list[dict[str, object]]) -> None:
    counts = Counter((row["bucket"], row["normalized_category"]) for row in rows)

    with SUMMARY_OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["bucket", "normalized_category", "use_case_count"]
        )
        writer.writeheader()
        for (bucket, category), count in sorted(counts.items()):
            writer.writerow(
                {
                    "bucket": bucket,
                    "normalized_category": category,
                    "use_case_count": count,
                }
            )


def quality_issue_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    issues = []
    issue_descriptions = dict(ISSUE_RULES)

    for row in rows:
        flags = set(row["quality_flags"].split(";")) if row["quality_flags"] else set()
        flags.discard("")
        flags.add(row["normalized_category"])

        for issue_type, description in issue_descriptions.items():
            if issue_type not in flags:
                continue
            review_notes = MANUAL_REVIEW_NOTES.get((issue_type, row["original_label"]), "")
            issues.append(
                {
                    "issue_type": issue_type,
                    "issue_description": description,
                    "file_id": row["file_id"],
                    "bucket": row["bucket"],
                    "normalized_category": row["normalized_category"],
                    "original_label": row["original_label"],
                    "customer_quote_count": row["customer_quote_count"],
                    "voxel_quote_count": row["voxel_quote_count"],
                    "evidence_count": row["evidence_count"],
                    "evidence_quotes": row["evidence_quotes"],
                    "review_notes": review_notes,
                }
            )

    return issues


def write_quality_issues(rows: list[dict[str, object]]) -> None:
    issues = quality_issue_rows(rows)
    fieldnames = [
        "issue_type",
        "issue_description",
        "file_id",
        "bucket",
        "normalized_category",
        "original_label",
        "customer_quote_count",
        "voxel_quote_count",
        "evidence_count",
        "evidence_quotes",
        "review_notes",
    ]

    with QUALITY_ISSUES_OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(issues)

    summary_counts = Counter(issue["issue_type"] for issue in issues)
    with QUALITY_SUMMARY_OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["issue_type", "row_count"])
        writer.writeheader()
        for issue_type, count in sorted(summary_counts.items()):
            writer.writerow({"issue_type": issue_type, "row_count": count})


def main() -> None:
    rows = flatten_use_cases()
    write_csv(rows)
    write_taxonomy_summary(rows)
    write_quality_issues(rows)

    safety_count = sum(row["bucket"] == "safety_use_cases" for row in rows)
    nonsafety_count = sum(row["bucket"] == "nonsafety_use_cases" for row in rows)

    print(f"Wrote {OUT_PATH}")
    print(f"Wrote {SUMMARY_OUT_PATH}")
    print(f"Wrote {QUALITY_ISSUES_OUT_PATH}")
    print(f"Wrote {QUALITY_SUMMARY_OUT_PATH}")
    print(f"Rows: {len(rows)}")
    print(f"Safety use cases: {safety_count}")
    print(f"Non-safety use cases: {nonsafety_count}")


if __name__ == "__main__":
    main()
