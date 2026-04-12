#!/usr/bin/env python3
"""
Load anonymized Voxel call extractions, build a long-table dataset, assign themes,
flag extraction-quality issues, compute row-level trust heuristics, and write CSV
summaries + figures to outputs/.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_MPL = ROOT / ".mplconfig"
_MPL.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPL))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

DATA_DIR = ROOT / "safety-nonsafety"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())


def norm_quote(q: str) -> str:
    return norm_ws(q).lower()


def speaker_is_voxel(speaker: str) -> bool:
    """
    Internal reps in this dataset use @voxelai.com (see evidence[].speaker).
    Match the email domain, not a loose substring on 'voxel' in free text.
    """
    s = (speaker or "").lower()
    return "voxelai.com" in s or "@voxelai" in s


def load_records() -> pd.DataFrame:
    rows: list[dict] = []
    for path in sorted(DATA_DIR.glob("*.json")):
        call_id = path.stem
        raw = json.loads(path.read_text(encoding="utf-8"))
        ex = raw.get("extraction") or {}
        meta_title = raw.get("meeting_title")
        start_time = raw.get("start_time")
        for bucket, key in (
            ("safety", "safety_use_cases"),
            ("nonsafety", "nonsafety_use_cases"),
        ):
            for idx, uc in enumerate(ex.get(key) or []):
                label = uc.get("label") or ""
                description = uc.get("description") or ""
                ev = uc.get("evidence") or []
                quotes = [norm_ws(e.get("quote") or "") for e in ev]
                speakers = [e.get("speaker") or "" for e in ev]
                q_norms = [norm_quote(q) for q in quotes if q]
                text_blob = norm_ws(f"{label} {description} {' '.join(quotes)}").lower()
                rows.append(
                    {
                        "call_id": call_id,
                        "meeting_title": meta_title,
                        "start_time": start_time,
                        "bucket": bucket,
                        "use_case_index": idx,
                        "label": label,
                        "label_norm": norm_ws(label.lower()),
                        "description": description,
                        "evidence_count": len(ev),
                        "evidence_text": " | ".join(quotes),
                        "all_quotes_norm": " || ".join(q_norms),
                        "text_blob": text_blob,
                        "voxel_evidence_share": (
                            sum(1 for sp in speakers if speaker_is_voxel(sp))
                            / len(speakers)
                            if speakers
                            else None
                        ),
                    }
                )
    return pd.DataFrame(rows)


# Nonsafety themes: ordered rules, first match wins. match_all=True means every keyword must appear.
#
# peripheral_commerce_customs_adjacent runs first so grocery / food-hygiene / hair-net language
# (e.g. "hair net", "beard net") lands in a side bucket: real signal for some ICPs, but not the
# core industrial warehouse story Voxel scales on today—keeps dock/yard and logistics themes clean.
# privacy_identity_sensitive is early to pull sensitive identity use cases ahead of broad "security".
THEME_RULES: list[tuple[str, tuple[str, ...], bool]] = [
    (
        "peripheral_commerce_customs_adjacent",
        (
            "customs",
            "conversational ai overlay",
            "iot devices for the general supply chain",
            "merchandising",
            "end-cap",
            "fabric cutting",
            "grocery",
            "restaurant",
            "food hygiene",
            "hair net",
            "beard net",
        ),
        False,
    ),
    (
        "privacy_identity_sensitive",
        ("facial recognition", "identify individuals", "identity resolution"),
        False,
    ),
    (
        # CV on existing cameras: dwell, doors, plates—ops metrics adjacent to safety installs.
        "dock_door_loading_ops",
        (
            "open door duration",
            "door duration",
            "dock door",
            "dock plates",
            "loading dock",
            "dry dock",
        ),
        False,
    ),
    (
        "pit_parking_flow_idle",
        (
            "parking duration",
            "no-parking",
            "no‑parking",
            "charger parking",
            "fork truck idle",
            "pit parking",
            "aisle flow",
        ),
        False,
    ),
    (
        # How vision output survives IT: feeds into BI, EHS stacks, tickets—not a generic "API" theme.
        "integrations_data_export",
        (
            "api",
            "data export",
            "export operational data",
            "external bi",
            "ehs systems",
            "integration",
            "workflow tool",
            "deep link",
            "email",
        ),
        False,
    ),
    (
        "investigations_evidence_timestamps",
        (
            "investigation",
            "timestamp",
            "exoneration",
            "crash",
            "incident investigations",
        ),
        False,
    ),
    (
        "reporting_executive_stakeholders",
        (
            "executive",
            "shareholder",
            "quarterly",
            "weekly trend",
            "corporate view",
            "year-over-year",
            "trend reporting",
            "reporting",
        ),
        False,
    ),
    (
        # Enterprise governance: cross-site visibility and comparison—not a chart for its own sake.
        "analytics_dashboards_benchmarks",
        (
            "heatmap",
            "heat map",
            "boards",
            "dashboard",
            "analytics",
            "benchmarking",
            "cross-site",
            "cross‑site",
            "usage analytics",
        ),
        False,
    ),
    (
        "alert_tuning_scoping_fidelity",
        (
            "false positive",
            "alert volume",
            "noise reduction",
            "re-scope",
            "rescoping",
            "selective use case",
            "precision",
            "threshold",
        ),
        False,
    ),
    (
        "actions_coaching_adoption",
        (
            "actions",
            "coaching",
            "accountability",
            "training",
            "gamif",
            "supervisor",
            "adoption",
            "engagement",
        ),
        False,
    ),
    (
        # Footage as system of record for finance / insurance / liability—not only EHS.
        "cost_risk_financial_proof",
        (
            "shrink",
            "property damage",
            "repair cost",
            "workers comp",
            "worker's comp",
            "workers’ comp",
            "premium",
            "claims",
        ),
        False,
    ),
    (
        "inventory_security_loss",
        ("sensitive-inventory", "security", "after-hours", "area control"),
        False,
    ),
    (
        "throughput_layout_productivity",
        (
            "productivity",
            "pallet stack",
            "throughput",
            "congestion",
            "wearable",
            "operational productivity",
        ),
        False,
    ),
    ("regulatory_compliance_positioning", ("obstruction", "federal"), True),
    ("operational_shutdown_controls", ("machine shutdown", "operations"), True),
]


def assign_theme(text_blob: str) -> str:
    """Single theme per row; first matching rule in THEME_RULES wins."""
    t = text_blob.lower()
    for theme, keys, match_all in THEME_RULES:
        if match_all:
            if all(k in t for k in keys):
                return theme
        elif any(k in t for k in keys):
            return theme
    return "other_or_mixed"


def compute_trust_score(
    evidence_count: int,
    voxel_evidence_share: float | None,
    flag_hedged_quote: bool,
) -> float:
    """
    Heuristic 0–1 score for triage only (not a model, not calibrated).
    Intent: reward customer-attributed lines, a second corroborating snippet, and
    non-hedged quotes—without letting evidence_count run away.
    voxel_evidence_share None → buyer_voice 0 (no speaker attribution).
    """
    ec = int(evidence_count)
    if ec < 1:
        corroboration = 0.0
    else:
        corroboration = min(0.35, 0.175 * min(float(ec), 2.0))
    if voxel_evidence_share is None:
        buyer_voice = 0.0
    else:
        buyer_voice = (1.0 - float(voxel_evidence_share)) * 0.45
    quote_clarity = 0.0 if flag_hedged_quote else 0.2
    return round(min(1.0, corroboration + buyer_voice + quote_clarity), 3)


def add_trust_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Same formula as compute_trust_score, vectorized; NaN share → buyer_voice 0."""
    ec = df["evidence_count"].astype(float).to_numpy()
    corroboration = np.where(
        ec < 1,
        0.0,
        np.minimum(0.35, 0.175 * np.minimum(ec, 2.0)),
    )
    share = df["voxel_evidence_share"]
    buyer_voice = np.where(
        share.isna().to_numpy(),
        0.0,
        (1.0 - share.astype(float).to_numpy()) * 0.45,
    )
    quote_clarity = np.where(df["flag_hedged_quote"].to_numpy(), 0.0, 0.2)
    raw = corroboration + buyer_voice + quote_clarity
    df["trust_score"] = np.round(np.minimum(raw, 1.0), 3)
    return df


def cross_bucket_quote_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Per call_id: true if any normalized quote appears as evidence on both a safety row
    and a nonsafety row in that call. Quotes are taken from each row's all_quotes_norm,
    split on ' || '; matching is exact string equality after norm_quote (lower + ws).
    """
    per_call: list[dict] = []
    for call_id, g in df.groupby("call_id"):
        by_q: dict[str, set[str]] = {}
        for _, r in g.iterrows():
            b = r["bucket"]
            if not r["all_quotes_norm"]:
                continue
            for q in str(r["all_quotes_norm"]).split(" || "):
                if not q:
                    continue
                by_q.setdefault(q, set()).add(b)
        dup_q = [q for q, buckets in by_q.items() if buckets == {"safety", "nonsafety"}]
        per_call.append(
            {
                "call_id": call_id,
                "cross_bucket_dup_quote_count": len(dup_q),
                "has_cross_bucket_dup": bool(dup_q),
            }
        )
    return pd.DataFrame(per_call)


def same_call_label_dup_across_buckets(df: pd.DataFrame) -> pd.Series:
    def dup_row(call_df: pd.DataFrame) -> bool:
        s = set(call_df.loc[call_df["bucket"] == "safety", "label_norm"])
        n = set(call_df.loc[call_df["bucket"] == "nonsafety", "label_norm"])
        return bool(s & n)

    return df.groupby("call_id").apply(dup_row)


def is_short_substantive_evidence(all_quotes_norm: str) -> bool:
    """
    True when all *non-empty* quotes are jointly very short (<35 chars joined).
    Ignores empty evidence lines so separator-only strings (e.g. " | " from blank
    quotes) do not trigger a false positive.
    """
    raw = str(all_quotes_norm).strip()
    if not raw:
        return False
    parts = [p.strip() for p in raw.split(" || ") if p.strip()]
    if not parts:
        return False
    combined = " | ".join(parts)
    return len(combined) < 35


def add_quality_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["theme"] = df["text_blob"].map(assign_theme)

    df["flag_no_evidence"] = df["evidence_count"] == 0
    df["flag_single_short_quote"] = df["all_quotes_norm"].map(
        is_short_substantive_evidence
    )
    df["flag_voxel_only_evidence"] = df["voxel_evidence_share"].fillna(0) >= 1.0
    df["flag_hedged_quote"] = (
        df["evidence_text"]
        .str.lower()
        .str.contains(
            r"\b(?:maybe|i think|not sure|sort of|kind of|might be|could be)\b",
            regex=True,
            na=False,
        )
    )

    dup_calls = cross_bucket_quote_duplicates(df).set_index("call_id")
    df["call_has_cross_bucket_quote_dup"] = (
        df["call_id"].map(dup_calls["has_cross_bucket_dup"]).fillna(False)
    )
    label_dups = same_call_label_dup_across_buckets(df)
    df["call_has_duplicate_label_across_buckets"] = (
        df["call_id"].map(label_dups).fillna(False)
    )

    df["flag_same_label_both_buckets_this_call"] = False
    for _call_id, g in df.groupby("call_id"):
        s_labels = set(g.loc[g["bucket"] == "safety", "label_norm"])
        n_labels = set(g.loc[g["bucket"] == "nonsafety", "label_norm"])
        overlap = s_labels & n_labels
        if not overlap:
            continue
        hit = g["label_norm"].isin(overlap)
        df.loc[g.index[hit], "flag_same_label_both_buckets_this_call"] = True

    df = add_trust_scores(df)
    return df


def setup_mpl_style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.alpha": 0.28,
            "grid.linestyle": "--",
            "grid.color": "#b0c4de",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "semibold",
            "axes.titlesize": 12,
            "font.size": 10,
        }
    )


def plot_bar(series: pd.Series, title: str, fname: str, rotate: bool = True) -> None:
    setup_mpl_style()
    fig_h = max(4.0, 0.38 * len(series))
    _, ax = plt.subplots(figsize=(10, fig_h))
    s = series.sort_values(ascending=True)
    n = len(s)
    cmap = plt.get_cmap("Blues")
    colors = cmap(np.linspace(0.35, 0.82, max(n, 1)))
    s.plot(kind="barh", ax=ax, color=colors, edgecolor="#dfe6ee", linewidth=0.5)
    ax.set_title(title, pad=12, color="#1c2833")
    ax.grid(axis="x", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["left"].set_color("#aeb6bf")
    ax.spines["bottom"].set_color("#aeb6bf")
    ax.tick_params(colors="#2c3e50")
    plt.tight_layout()
    plt.savefig(OUT / fname, dpi=150, bbox_inches="tight")
    plt.close()


def export_theme_tfidf_audit(df: pd.DataFrame, top_n: int = 12) -> None:
    """
    For each nonsafety theme, report top TF-IDF terms over label+description only
    (not quotes) so the table audits rule buckets without double-counting evidence text.
    """
    ns = df[df["bucket"] == "nonsafety"]
    if ns.empty:
        return
    docs = (
        ns["label"].fillna("").str.lower()
        + " "
        + ns["description"].fillna("").str.lower()
    ).tolist()
    vectorizer = TfidfVectorizer(
        max_features=800,
        ngram_range=(1, 2),
        min_df=1,
        max_df=0.95,
        stop_words="english",
    )
    X = vectorizer.fit_transform(docs)
    names = np.array(vectorizer.get_feature_names_out())
    themes = ns["theme"].to_numpy()
    rows: list[dict] = []
    for th in sorted(ns["theme"].unique()):
        mask = themes == th
        if not mask.any():
            continue
        sub = X[mask]
        mu = np.asarray(sub.mean(axis=0)).ravel()
        order = np.argsort(mu)[::-1][:top_n]
        for rank, j in enumerate(order, start=1):
            if mu[j] <= 0:
                break
            rows.append(
                {
                    "theme": th,
                    "rank": rank,
                    "term": names[j],
                    "mean_tfidf": round(float(mu[j]), 5),
                }
            )
    pd.DataFrame(rows).to_csv(OUT / "theme_tfidf_top_terms.csv", index=False)


def all_calls_coverage(df: pd.DataFrame) -> pd.DataFrame:
    """Include calls with zero extracted use cases (present on disk but absent from long table)."""
    on_disk = sorted(p.stem for p in DATA_DIR.glob("*.json"))
    seen = set(df["call_id"].unique())
    rows = []
    for cid in on_disk:
        rows.append(
            {
                "call_id": cid,
                "in_long_table": cid in seen,
                "safety_n": int(
                    df.loc[(df["call_id"] == cid) & (df["bucket"] == "safety")].shape[0]
                ),
                "nonsafety_n": int(
                    df.loc[
                        (df["call_id"] == cid) & (df["bucket"] == "nonsafety")
                    ].shape[0]
                ),
            }
        )
    return pd.DataFrame(rows)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Build long-table CSVs and figures from call JSON."
    )
    p.add_argument(
        "--list-dup-calls",
        type=int,
        nargs="?",
        const=50,
        metavar="N",
        default=None,
        help="Print up to N call_ids with cross-bucket duplicate quotes (default 50 if flag given).",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    df = load_records()
    df = add_quality_flags(df)

    df.to_csv(OUT / "use_cases_long.csv", index=False)
    all_calls_coverage(df).to_csv(OUT / "all_calls_coverage.csv", index=False)

    summary_calls = (
        df.groupby("call_id")
        .agg(
            safety_n=("bucket", lambda s: (s == "safety").sum()),
            nonsafety_n=("bucket", lambda s: (s == "nonsafety").sum()),
            total_n=("bucket", "size"),
        )
        .reset_index()
    )
    summary_calls.to_csv(OUT / "per_call_counts.csv", index=False)

    # Theme stats (nonsafety primary)
    ns = df[df["bucket"] == "nonsafety"]
    theme_counts = ns["theme"].value_counts()
    theme_counts.to_csv(OUT / "nonsafety_theme_counts.csv", header=["count"])

    theme_calls = ns.groupby("theme")["call_id"].nunique().sort_values(ascending=False)
    theme_calls.to_csv(
        OUT / "nonsafety_theme_distinct_calls.csv", header=["distinct_calls"]
    )

    export_theme_tfidf_audit(df)

    # Quality incidence (row-level)
    flags = {
        "no_evidence": df["flag_no_evidence"].mean(),
        "single_short_quote_under_35chars": df["flag_single_short_quote"].mean(),
        "voxel_only_evidence": df["flag_voxel_only_evidence"].mean(),
        "hedged_quote": df["flag_hedged_quote"].mean(),
        "same_label_both_buckets_this_row": df[
            "flag_same_label_both_buckets_this_call"
        ].mean(),
    }
    pd.Series(flags).to_csv(OUT / "quality_flag_rates.csv", header=["rate"])

    call_dup_rate = (
        df.groupby("call_id")["call_has_cross_bucket_quote_dup"].first().mean()
    )
    call_label_dup_rate = (
        df.groupby("call_id")["call_has_duplicate_label_across_buckets"].first().mean()
    )
    pd.Series(
        {
            "calls_with_cross_bucket_duplicate_quote": call_dup_rate,
            "calls_with_duplicate_label_across_buckets": call_label_dup_rate,
        }
    ).to_csv(OUT / "call_level_dup_rates.csv", header=["rate"])

    def _trust_agg(sub: pd.DataFrame) -> dict:
        ts = sub["trust_score"]
        return {
            "n": int(len(ts)),
            "mean": float(ts.mean()),
            "p25": float(ts.quantile(0.25)),
            "median": float(ts.median()),
            "p75": float(ts.quantile(0.75)),
            "pct_ge_0_5": float((ts >= 0.5).mean()),
        }

    trust_rows: list[dict] = []
    trust_rows.append({"bucket": "all", **_trust_agg(df)})
    for b in ("safety", "nonsafety"):
        trust_rows.append({"bucket": b, **_trust_agg(df[df["bucket"] == b])})
    pd.DataFrame(trust_rows).to_csv(OUT / "trust_score_summary.csv", index=False)

    # Figures for memo
    plot_bar(
        theme_counts, "Nonsafety use cases by theme", "fig_nonsafety_theme_counts.png"
    )
    plot_bar(
        df.groupby("call_id").size().value_counts().sort_index(),
        "Distribution: total extracted use cases per call",
        "fig_use_cases_per_call_dist.png",
        rotate=False,
    )
    plot_bar(
        pd.Series(flags) * 100,
        "Row-level quality flags (% of all extracted use cases)",
        "fig_quality_flags_pct.png",
    )

    # Console summary for quick sanity check
    n_disk = len(list(DATA_DIR.glob("*.json")))
    print(
        "json_files",
        n_disk,
        "calls_with_rows",
        df["call_id"].nunique(),
        "rows",
        len(df),
    )
    print("nonsafety themes (distinct calls):\n", theme_calls.head(12))

    if args.list_dup_calls is not None:
        dup_tab = cross_bucket_quote_duplicates(df)
        dup_ids = sorted(
            dup_tab.loc[dup_tab["has_cross_bucket_dup"], "call_id"].astype(str).tolist()
        )
        n_show = min(args.list_dup_calls, len(dup_ids))
        print(
            f"\ncross_bucket_dup_calls: {len(dup_ids)} total, printing {n_show} call_id(s):"
        )
        for cid in dup_ids[:n_show]:
            print(cid)


if __name__ == "__main__":
    main()
