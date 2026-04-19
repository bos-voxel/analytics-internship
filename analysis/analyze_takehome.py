#!/usr/bin/env python3
"""Normalize the internship take-home dataset and write supporting outputs."""

from __future__ import annotations

import csv
import json
import os
import re
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "safety-nonsafety"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"


@dataclass(frozen=True)
class ThemeRule:
    slug: str
    family: str
    theme: str
    keywords: tuple[str, ...]


THEME_RULES = (
    ThemeRule(
        slug="actions_accountability",
        family="Workflow / reporting / adoption",
        theme="Actions / accountability workflow",
        keywords=(
            " action ",
            " actions ",
            " assign ",
            " assigned ",
            " assignee ",
            " assignees ",
            " owner ",
            " ownership ",
            " due date ",
            " due dates ",
            " reminder ",
            " reminders ",
            " subscriber ",
            " subscribers ",
            " contributor ",
            " contributors ",
            " close the loop ",
            " reassign ",
            " reassignment ",
            " overdue action ",
            " overdue actions ",
        ),
    ),
    ThemeRule(
        slug="boards_role_views",
        family="Workflow / reporting / adoption",
        theme="Boards / role-based views",
        keywords=(
            " board ",
            " boards ",
            " role based ",
            " role based access ",
            " role based boards ",
            " role based views ",
            " shift based ",
            " shift dashboards ",
            " camera access ",
            " filtered default views ",
            " personalized dashboard ",
        ),
    ),
    ThemeRule(
        slug="reporting_rollups_exports",
        family="Workflow / reporting / adoption",
        theme="Reporting / exports / rollups",
        keywords=(
            " report ",
            " reports ",
            " reporting ",
            " summary ",
            " summary view ",
            " dashboard ",
            " dashboards ",
            " analytics ",
            " benchmark ",
            " benchmarking ",
            " rollup ",
            " roll up ",
            " executive view ",
            " executive reporting ",
            " shareholder ",
            " historical data ",
            " csv ",
            " pdf ",
            " ppt ",
            " export ",
            " exports ",
            " api ",
            " integration ",
            " heatmap ",
            " heatmaps ",
            " marker ",
            " markers ",
            " subscription ",
            " subscriptions ",
            " homepage ",
            " daily report ",
            " email ",
            " emails ",
            " notifications ",
            " usage analytics ",
            " login ",
            " logins ",
        ),
    ),
    ThemeRule(
        slug="adoption_training_change_management",
        family="Workflow / reporting / adoption",
        theme="Adoption / training / change management",
        keywords=(
            " adoption ",
            " train ",
            " training ",
            " trained ",
            " log into the platform ",
            " log into the dashboard ",
            " product changes ",
            " ui changes ",
            " deep links ",
            " spanish ",
            " localization ",
            " proactive communication ",
        ),
    ),
    ThemeRule(
        slug="ops_flow_efficiency",
        family="Operations flow / efficiency",
        theme="Flow / dwell / congestion / productivity",
        keywords=(
            " door open ",
            " open door ",
            " door duration ",
            " parking duration ",
            " dwell ",
            " congestion ",
            " conveyor ",
            " jam ",
            " turn time ",
            " turn times ",
            " turn time management ",
            " turnaround ",
            " trailer detention ",
            " trailer pull away ",
            " trailer pull away ",
            " trailer pull away detection ",
            " idle ",
            " idling ",
            " bottleneck ",
            " bottlenecks ",
            " pallet flow ",
            " staffing ",
            " productivit ",
            " efficiency ",
            " operational flow ",
            " operational anomaly ",
            " customer service area ",
            " cutting area ",
            " waiting ",
            " end cap ",
            " charger parking ",
            " truck wash ",
            " pile up ",
        ),
    ),
    ThemeRule(
        slug="asset_security_loss_liability",
        family="Asset / product / facility protection",
        theme="Security / shrink / liability / investigations",
        keywords=(
            " security ",
            " restricted ",
            " after hours ",
            " after hours presence ",
            " intrusion ",
            " unauthorized ",
            " license plate ",
            " perimeter ",
            " cctv ",
            " fence ",
            " theft ",
            " shrink ",
            " loss prevention ",
            " liability ",
            " customer incident ",
            " evidence capture ",
            " exoneration ",
            " claims ",
            " damage ",
            " property damage ",
            " asset damage ",
            " lockup fixture ",
            " front of store ",
            " gate driver ",
            " body blurring ",
        ),
    ),
    ThemeRule(
        slug="product_quality_food",
        family="Asset / product / facility protection",
        theme="Product quality / food compliance",
        keywords=(
            " quality ",
            " inspection ",
            " visual inspection ",
            " food safety ",
            " food hygiene ",
            " hair net ",
            " hair nets ",
            " hairnet ",
            " beard net ",
            " beard nets ",
            " beardnet ",
            " controlled environment ",
            " controlled environments ",
            " product condition ",
            " spoilage ",
            " out of spec ",
            " packaging state ",
        ),
    ),
    ThemeRule(
        slug="commercial_deployment_admin",
        family="Admin / commercial / implementation noise",
        theme="Commercial / deployment / implementation",
        keywords=(
            " contract ",
            " renewal ",
            " commercial ",
            " pricing ",
            " price ",
            " vendor ",
            " budget ",
            " pilot ",
            " trial ",
            " rollout ",
            " deployment ",
            " stakeholder ",
            " stakeholders ",
            " support ",
            " troubleshooting ",
            " existing camera ",
            " camera environment ",
            " camera coverage ",
            " blind spot ",
            " governance ",
            " paperwork ",
            " implementation ",
            " it burden ",
            " it onboarding ",
            " nvr ",
            " vms ",
            " camera infrastructure ",
            " internal review ",
            " business case ",
            " expansion decision ",
            " follow up around internal planning ",
            " commercial options ",
            " multi site rollout ",
            " multi site ",
            " false positive ",
            " false positives ",
            " false negative ",
            " false negatives ",
            " accuracy ",
            " precision ",
        ),
    ),
    ThemeRule(
        slug="speculative_unrelated",
        family="Admin / commercial / implementation noise",
        theme="Speculative / unrelated asks",
        keywords=(
            " hot desk ",
            " hotel desk ",
            " seat allocation ",
            " office usage ",
            " attendance visibility ",
            " wearable ",
            " drone ",
            " iot ",
            " conversational ai ",
            " global regulation ",
            " velocityehs ",
            " machine shutdown ",
        ),
    ),
)


def normalize_text(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", " ", value.lower())
    return f" {' '.join(cleaned.split())} "


def score_rule(text: str, rule: ThemeRule) -> int:
    return sum(1 for keyword in rule.keywords if keyword in text)


def classify_theme(label: str, description: str) -> tuple[str, str]:
    text = normalize_text(f"{label} {description}")
    best_rule = None
    best_score = 0
    for rule in THEME_RULES:
        score = score_rule(text, rule)
        if score > best_score:
            best_rule = rule
            best_score = score
    if best_rule is None:
        return ("Misc. adjacent", "Misc. adjacent")
    return (best_rule.family, best_rule.theme)


def evidence_source(evidence: list[dict[str, str]]) -> tuple[str, int, int, int]:
    counts = Counter()
    for item in evidence:
        speaker = item.get("speaker", "")
        if "@voxelai.com" in speaker:
            counts["voxel"] += 1
        elif "@" in speaker:
            counts["customer"] += 1
        else:
            counts["unknown"] += 1

    if counts["customer"] and counts["voxel"]:
        bucket = "mixed"
    elif counts["customer"] and not counts["voxel"] and not counts["unknown"]:
        bucket = "customer_only"
    elif counts["voxel"] and not counts["customer"] and not counts["unknown"]:
        bucket = "voxel_only"
    elif counts["unknown"] and not counts["customer"] and not counts["voxel"]:
        bucket = "unknown_only"
    else:
        bucket = "mixed_or_unknown"

    return bucket, counts["customer"], counts["voxel"], counts["unknown"]


def load_calls() -> list[dict]:
    calls = []
    for path in sorted(DATA_DIR.glob("*.json")):
        with path.open() as handle:
            payload = json.load(handle)
        payload["_source_file"] = path.name
        calls.append(payload)
    return calls


def build_overlap_index(calls: list[dict]) -> tuple[dict[str, set[str]], set[str]]:
    overlap_by_file: dict[str, set[str]] = {}
    dataset_overlap: set[str] = set()

    safety_seen: set[str] = set()
    nonsafety_seen: set[str] = set()

    for call in calls:
        source_file = call["_source_file"]
        extraction = call["extraction"]
        safety_labels = {
            normalize_text(item["label"]).strip()
            for item in extraction.get("safety_use_cases", []) or []
        }
        nonsafety_labels = {
            normalize_text(item["label"]).strip()
            for item in extraction.get("nonsafety_use_cases", []) or []
        }
        overlap_by_file[source_file] = safety_labels & nonsafety_labels
        safety_seen |= safety_labels
        nonsafety_seen |= nonsafety_labels

    dataset_overlap = safety_seen & nonsafety_seen
    return overlap_by_file, dataset_overlap


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def make_visuals(theme_rows: list[dict], normalized_rows: list[dict]) -> None:
    os.environ.setdefault(
        "MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "voxel_takehome_mplconfig")
    )

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.style.use("ggplot")

    nonsafety_theme_rows = [row for row in theme_rows if row["bucket"] == "nonsafety"]
    plot_rows = sorted(
        nonsafety_theme_rows, key=lambda row: int(row["mention_count"]), reverse=True
    )[:8]

    labels = [row["normalized_theme"] for row in plot_rows]
    raw_counts = [int(row["mention_count"]) for row in plot_rows]
    trust_counts = [int(row["trust_gated_mentions"]) for row in plot_rows]
    y_positions = list(range(len(labels)))

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(
        [y + 0.18 for y in y_positions],
        raw_counts,
        height=0.34,
        color="#9ecae1",
        label="Raw mentions",
    )
    ax.barh(
        [y - 0.18 for y in y_positions],
        trust_counts,
        height=0.34,
        color="#3182bd",
        label="Trust-gated mentions",
    )
    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("Mentions")
    ax.set_title("Non-safety themes before and after cleanup")
    ax.legend(loc="lower right")

    for i, value in enumerate(raw_counts):
        ax.text(value + 0.5, i + 0.18, str(value), va="center", fontsize=9)
    for i, value in enumerate(trust_counts):
        ax.text(value + 0.5, i - 0.18, str(value), va="center", fontsize=9)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "theme_raw_vs_trust_gated.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    nonsafety_rows = [row for row in normalized_rows if row["bucket"] == "nonsafety"]
    funnel_labels = [
        "All non-safety rows",
        "With customer voice",
        "Plus >1 quote",
        "Plus no safety overlap",
        "Plus no admin/commercial noise",
    ]
    funnel_counts = [
        len(nonsafety_rows),
        sum(1 for row in nonsafety_rows if row["has_customer_voice"] == "True"),
        sum(
            1
            for row in nonsafety_rows
            if row["has_customer_voice"] == "True" and row["thin_evidence"] == "False"
        ),
        sum(
            1
            for row in nonsafety_rows
            if row["has_customer_voice"] == "True"
            and row["thin_evidence"] == "False"
            and row["cross_bucket_overlap_within_call"] == "False"
        ),
        sum(1 for row in nonsafety_rows if row["trust_gate_passes"] == "True"),
    ]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.barh(
        list(range(len(funnel_labels))),
        funnel_counts,
        color=["#bdbdbd", "#9ecae1", "#6baed6", "#4292c6", "#08519c"],
    )
    ax.set_yticks(list(range(len(funnel_labels))))
    ax.set_yticklabels(funnel_labels)
    ax.invert_yaxis()
    ax.set_xlabel("Rows")
    ax.set_title("How the non-safety set shrinks under review checks")

    for bar, value in zip(bars, funnel_counts):
        ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height() / 2, str(value), va="center")

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "trust_funnel.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    calls = load_calls()
    overlap_by_file, _dataset_overlap = build_overlap_index(calls)

    normalized_rows: list[dict] = []
    quality_rows: list[dict] = []

    for call in calls:
        source_file = call["_source_file"]
        extraction = call["extraction"]
        for bucket, key in (("safety", "safety_use_cases"), ("nonsafety", "nonsafety_use_cases")):
            for item in extraction.get(key, []) or []:
                family, theme = classify_theme(item["label"], item.get("description", ""))
                evidence = item.get("evidence", []) or []
                evidence_class, customer_quotes, voxel_quotes, unknown_quotes = evidence_source(
                    evidence
                )
                normalized_label = normalize_text(item["label"]).strip()
                cross_bucket_overlap = normalized_label in overlap_by_file[source_file]
                likely_not_true_use_case = family == "Admin / commercial / implementation noise"
                has_customer_voice = customer_quotes > 0
                thin_evidence = len(evidence) <= 1
                trust_gate_passes = (
                    has_customer_voice
                    and not cross_bucket_overlap
                    and not likely_not_true_use_case
                    and not thin_evidence
                )

                row = {
                    "source_file": source_file,
                    "meeting_title": call["meeting_title"],
                    "start_time": call["start_time"],
                    "bucket": bucket,
                    "raw_label": item["label"],
                    "normalized_family": family,
                    "normalized_theme": theme,
                    "description": item.get("description", ""),
                    "evidence_class": evidence_class,
                    "customer_quote_count": customer_quotes,
                    "voxel_quote_count": voxel_quotes,
                    "unknown_quote_count": unknown_quotes,
                    "evidence_quote_count": len(evidence),
                    "cross_bucket_overlap_within_call": str(cross_bucket_overlap),
                    "likely_not_true_use_case": str(likely_not_true_use_case),
                    "has_customer_voice": str(has_customer_voice),
                    "thin_evidence": str(thin_evidence),
                    "trust_gate_passes": str(trust_gate_passes),
                    "first_quote": evidence[0]["quote"] if evidence else "",
                }
                normalized_rows.append(row)

                flags = []
                if cross_bucket_overlap:
                    flags.append("cross_bucket_overlap_within_call")
                if evidence_class == "voxel_only":
                    flags.append("voxel_only_evidence")
                if likely_not_true_use_case:
                    flags.append("likely_not_true_use_case")
                if thin_evidence:
                    flags.append("thin_evidence")
                if flags:
                    quality_rows.append(
                        {
                            "source_file": source_file,
                            "meeting_title": call["meeting_title"],
                            "bucket": bucket,
                            "raw_label": item["label"],
                            "normalized_family": family,
                            "normalized_theme": theme,
                            "evidence_class": evidence_class,
                            "flags": "; ".join(flags),
                            "first_quote": evidence[0]["quote"] if evidence else "",
                        }
                    )

    summary_counter: dict[tuple[str, str, str], Counter] = defaultdict(Counter)
    calls_by_theme: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    customer_calls_by_theme: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    trust_gated_calls_by_theme: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    for row in normalized_rows:
        key = (row["bucket"], row["normalized_family"], row["normalized_theme"])
        summary_counter[key]["mention_count"] += 1
        if row["evidence_class"] == "voxel_only":
            summary_counter[key]["voxel_only_mentions"] += 1
        if row["customer_quote_count"] > 0:
            summary_counter[key]["mentions_with_customer_quotes"] += 1
            customer_calls_by_theme[key].add(row["source_file"])
        if row["cross_bucket_overlap_within_call"] == "True":
            summary_counter[key]["overlap_mentions"] += 1
        if row["thin_evidence"] == "True":
            summary_counter[key]["thin_evidence_mentions"] += 1
        if row["trust_gate_passes"] == "True":
            summary_counter[key]["trust_gated_mentions"] += 1
            trust_gated_calls_by_theme[key].add(row["source_file"])
        calls_by_theme[key].add(row["source_file"])

    theme_rows = []
    for key, counter in summary_counter.items():
        bucket, family, theme = key
        theme_rows.append(
            {
                "bucket": bucket,
                "normalized_family": family,
                "normalized_theme": theme,
                "mention_count": counter["mention_count"],
                "distinct_calls": len(calls_by_theme[key]),
                "distinct_customer_voiced_calls": len(customer_calls_by_theme[key]),
                "mentions_with_customer_quotes": counter["mentions_with_customer_quotes"],
                "voxel_only_mentions": counter["voxel_only_mentions"],
                "overlap_mentions": counter["overlap_mentions"],
                "thin_evidence_mentions": counter["thin_evidence_mentions"],
                "trust_gated_mentions": counter["trust_gated_mentions"],
                "trust_gated_distinct_calls": len(trust_gated_calls_by_theme[key]),
            }
        )
    theme_rows.sort(
        key=lambda row: (
            row["bucket"],
            -row["mention_count"],
            row["normalized_family"],
            row["normalized_theme"],
        )
    )

    write_csv(
        OUTPUT_DIR / "normalized_use_cases.csv",
        normalized_rows,
        [
            "source_file",
            "meeting_title",
            "start_time",
            "bucket",
            "raw_label",
            "normalized_family",
            "normalized_theme",
            "description",
            "evidence_class",
            "customer_quote_count",
            "voxel_quote_count",
            "unknown_quote_count",
            "evidence_quote_count",
            "cross_bucket_overlap_within_call",
            "likely_not_true_use_case",
            "has_customer_voice",
            "thin_evidence",
            "trust_gate_passes",
            "first_quote",
        ],
    )
    write_csv(
        OUTPUT_DIR / "theme_summary.csv",
        theme_rows,
        [
            "bucket",
            "normalized_family",
            "normalized_theme",
            "mention_count",
            "distinct_calls",
            "distinct_customer_voiced_calls",
            "mentions_with_customer_quotes",
            "voxel_only_mentions",
            "overlap_mentions",
            "thin_evidence_mentions",
            "trust_gated_mentions",
            "trust_gated_distinct_calls",
        ],
    )
    write_csv(
        OUTPUT_DIR / "trust_gated_theme_summary.csv",
        sorted(
            [row for row in theme_rows if row["bucket"] == "nonsafety"],
            key=lambda row: (
                -int(row["trust_gated_distinct_calls"]),
                -int(row["trust_gated_mentions"]),
                row["normalized_theme"],
            ),
        ),
        [
            "bucket",
            "normalized_family",
            "normalized_theme",
            "mention_count",
            "distinct_calls",
            "distinct_customer_voiced_calls",
            "mentions_with_customer_quotes",
            "voxel_only_mentions",
            "overlap_mentions",
            "thin_evidence_mentions",
            "trust_gated_mentions",
            "trust_gated_distinct_calls",
        ],
    )
    write_csv(
        OUTPUT_DIR / "quality_flags.csv",
        quality_rows,
        [
            "source_file",
            "meeting_title",
            "bucket",
            "raw_label",
            "normalized_family",
            "normalized_theme",
            "evidence_class",
            "flags",
            "first_quote",
        ],
    )
    make_visuals(theme_rows, normalized_rows)
    print(f"Wrote {OUTPUT_DIR / 'normalized_use_cases.csv'}")
    print(f"Wrote {OUTPUT_DIR / 'theme_summary.csv'}")
    print(f"Wrote {OUTPUT_DIR / 'trust_gated_theme_summary.csv'}")
    print(f"Wrote {OUTPUT_DIR / 'quality_flags.csv'}")
    print(f"Wrote {OUTPUT_DIR / 'theme_raw_vs_trust_gated.png'}")
    print(f"Wrote {OUTPUT_DIR / 'trust_funnel.png'}")


if __name__ == "__main__":
    main()
