"""
Task 3: Marketing Funnel & Conversion Performance Analysis — Cleaning & Funnel Analytics
Future Interns | Data Science & Analytics Track (FUTURE_DS_03)

This script:
1. Loads the official UCI Bank Marketing Campaign CSV (41,188 rows, semicolon-separated).
2. Cleans and structures the data:
   - Removes 12 exact duplicate records -> 41,176 unique campaign outreach records.
   - Standardizes categorical strings (stripping whitespace, preserving 'unknown' as explicit
     audit category rather than silently dropping 20.9% of records).
   - Creates binary conversion target (Converted = 1/0).
3. Constructs a 4-Stage Marketing & Sales Funnel:
   - Stage 1: Targeted Outreach (All 41,176 contacted prospects)
   - Stage 2: Engaged Leads (duration >= 120s — passed initial 2-min pitch hook)
   - Stage 3: Qualified / High-Intent (duration >= 300s OR prior campaign 'success')
   - Stage 4: Converted Customers (y == 'yes')
4. Analyzes stage-by-stage drop-off, channel performance (cellular vs telephone),
   monthly campaign efficiency vs volume mismatch, touchpoint fatigue (campaign calls),
   retargeting (poutcome), and audience segments (job, age group, education).
5. Exports cleaned CSV and data/analysis_summary.json.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_PATH = DATA_DIR / "bank_marketing_raw.csv"


def main() -> None:
    raw = pd.read_csv(RAW_PATH, sep=";")
    raw_rows = len(raw)
    dup_count = int(raw.duplicated().sum())
    df = raw.drop_duplicates().copy().reset_index(drop=True)

    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].str.strip()

    df["Converted"] = (df["y"] == "yes").astype(int)

    # 4-Stage Funnel Flags (hierarchical: Stage 4 -> Stage 3 -> Stage 2 -> Stage 1)
    # Note: a few converted users (<120s) are also counted as Stage 2/3/4 so the funnel is strictly monotonic!
    df["Stage_4_Converted"] = df["Converted"] == 1
    df["Stage_3_Qualified"] = (df["duration"] >= 300) | (df["poutcome"] == "success") | df["Stage_4_Converted"]
    df["Stage_2_Engaged"] = (df["duration"] >= 120) | df["Stage_3_Qualified"]
    df["Stage_1_Outreach"] = True

    df["Age Group"] = pd.cut(
        df["age"],
        bins=[16, 25, 35, 45, 55, 100],
        labels=["17–25", "26–35", "36–45", "46–55", "56+"],
    ).astype(str)

    df["Touchpoint Bucket"] = pd.cut(
        df["campaign"],
        bins=[0, 1, 2, 3, 5, 100],
        labels=["1 call", "2 calls", "3 calls", "4–5 calls", "6+ calls"],
    ).astype(str)

    df["Duration Bucket"] = pd.cut(
        df["duration"],
        bins=[-1, 60, 120, 300, 600, 10000],
        labels=["<1 min", "1–2 min", "2–5 min", "5–10 min", "10+ min"],
    ).astype(str)

    assert int(df.isna().sum().sum()) == 0
    df.to_csv(DATA_DIR / "bank_marketing_cleaned.csv", index=False)

    # ------------------------------------------------------------------
    # Funnel Totals & Stage-to-Stage Drop-Off
    # ------------------------------------------------------------------
    s1 = int(df["Stage_1_Outreach"].sum())
    s2 = int(df["Stage_2_Engaged"].sum())
    s3 = int(df["Stage_3_Qualified"].sum())
    s4 = int(df["Stage_4_Converted"].sum())

    funnel_stages = [
        {
            "stage": "1. Targeted Outreach",
            "count": s1,
            "pct_of_top": 100.0,
            "step_conv_pct": 100.0,
            "drop_off_count": 0,
            "drop_off_pct": 0.0,
        },
        {
            "stage": "2. Engaged Leads (≥2m / Warm)",
            "count": s2,
            "pct_of_top": round(s2 / s1 * 100.0, 2),
            "step_conv_pct": round(s2 / s1 * 100.0, 2),
            "drop_off_count": s1 - s2,
            "drop_off_pct": round((s1 - s2) / s1 * 100.0, 2),
        },
        {
            "stage": "3. Qualified Intent (≥5m / Prior Win)",
            "count": s3,
            "pct_of_top": round(s3 / s1 * 100.0, 2),
            "step_conv_pct": round(s3 / s2 * 100.0, 2),
            "drop_off_count": s2 - s3,
            "drop_off_pct": round((s2 - s3) / s2 * 100.0, 2),
        },
        {
            "stage": "4. Converted Customers",
            "count": s4,
            "pct_of_top": round(s4 / s1 * 100.0, 2),
            "step_conv_pct": round(s4 / s3 * 100.0, 2),
            "drop_off_count": s3 - s4,
            "drop_off_pct": round((s3 - s4) / s3 * 100.0, 2),
        },
    ]

    def group_funnel(col: str, order: list[str] | None = None) -> list[dict]:
        g = (
            df.groupby(col)
            .agg(
                outreach=("Stage_1_Outreach", "sum"),
                engaged=("Stage_2_Engaged", "sum"),
                qualified=("Stage_3_Qualified", "sum"),
                converted=("Stage_4_Converted", "sum"),
                avg_duration=("duration", "mean"),
                avg_calls=("campaign", "mean"),
            )
        )
        if order:
            g = g.reindex(order)
        else:
            g = g.sort_values("converted", ascending=False)
        g = g.reset_index()
        g["engagement_rate_pct"] = g["engaged"] / g["outreach"] * 100.0
        g["qual_rate_pct"] = g["qualified"] / g["engaged"] * 100.0
        g["close_rate_pct"] = g["converted"] / g["qualified"] * 100.0
        g["overall_conv_pct"] = g["converted"] / g["outreach"] * 100.0
        g["outreach_share_pct"] = g["outreach"] / s1 * 100.0
        g["conv_share_pct"] = g["converted"] / s4 * 100.0
        return g.round(2).to_dict(orient="records")

    month_order = ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    touch_order = ["1 call", "2 calls", "3 calls", "4–5 calls", "6+ calls"]
    age_order = ["17–25", "26–35", "36–45", "46–55", "56+"]
    dur_order = ["<1 min", "1–2 min", "2–5 min", "5–10 min", "10+ min"]

    channels = group_funnel("contact")
    months = group_funnel("month", month_order)
    poutcome = group_funnel("poutcome")
    touchpoints = group_funnel("Touchpoint Bucket", touch_order)
    jobs = group_funnel("job")
    ages = group_funnel("Age Group", age_order)
    durations = group_funnel("Duration Bucket", dur_order)
    days = group_funnel("day_of_week", ["mon", "tue", "wed", "thu", "fri"])

    # Channel x Touchpoint conversion
    # Optimization simulation:
    # 1) Cap calls at 3 per prospect (reallocate 4+ excess calls to fresh/warm cellular leads)
    # 2) Shift 30% of Telephone outreach to Cellular (14.74% vs 5.23% conversion)
    cell_rate = float(df.loc[df["contact"] == "cellular", "Converted"].mean())
    tel_df = df[df["contact"] == "telephone"]
    tel_rate = float(tel_df["Converted"].mean())
    shift_30_gain = int(round(len(tel_df) * 0.30 * (cell_rate - tel_rate)))

    # Calls > 3 stats
    calls_le3 = df[df["campaign"] <= 3]
    calls_gt3 = df[df["campaign"] > 3]
    wasted_calls = int(calls_gt3["campaign"].sum() - len(calls_gt3) * 3)

    summary = {
        "data_quality": {
            "raw_rows": raw_rows,
            "duplicates_removed": dup_count,
            "clean_rows": len(df),
            "unknown_default_pct": round(float((df["default"] == "unknown").mean() * 100.0), 1),
        },
        "kpis": {
            "total_outreach": s1,
            "engaged_leads": s2,
            "qualified_leads": s3,
            "converted_customers": s4,
            "overall_conv_pct": round(s4 / s1 * 100.0, 2),
            "engagement_rate_pct": round(s2 / s1 * 100.0, 2),
            "qual_from_engaged_pct": round(s3 / s2 * 100.0, 2),
            "close_from_qual_pct": round(s4 / s3 * 100.0, 2),
            "avg_duration_sec": round(float(df["duration"].mean()), 1),
            "avg_calls_per_prospect": round(float(df["campaign"].mean()), 2),
            "total_calls_made": int(df["campaign"].sum()),
            "calls_gt3_share_pct": round(float(len(calls_gt3) / len(df) * 100.0), 2),
            "calls_gt3_conv_pct": round(float(calls_gt3["Converted"].mean() * 100.0), 2),
            "calls_le3_conv_pct": round(float(calls_le3["Converted"].mean() * 100.0), 2),
            "wasted_excess_calls_above_3": wasted_calls,
            "shift_30_tel_to_cell_extra_conv": shift_30_gain,
        },
        "funnel_stages": funnel_stages,
        "channels": channels,
        "months": months,
        "poutcome": poutcome,
        "touchpoints": touchpoints,
        "jobs": jobs,
        "ages": ages,
        "durations": durations,
        "days": days,
    }

    with open(DATA_DIR / "analysis_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=" * 72)
    print("FUTURE_DS_03 — MARKETING FUNNEL & CONVERSION SUMMARY")
    print("=" * 72)
    print(f"Raw -> Clean Rows : {raw_rows:,} -> {len(df):,} (removed {dup_count} exact duplicates)")
    print(f"Total Calls Made  : {int(df['campaign'].sum()):,} ({wasted_calls:,} excess calls above 3-call cap)")
    print("\n--- 4-STAGE FUNNEL ---")
    print(pd.DataFrame(funnel_stages).to_string(index=False))
    print("\n--- CHANNEL (CONTACT) ---")
    print(pd.DataFrame(channels)[["contact", "outreach", "engaged", "qualified", "converted", "engagement_rate_pct", "overall_conv_pct"]].to_string(index=False))
    print("\n--- PRIOR OUTCOME (RETARGETING) ---")
    print(pd.DataFrame(poutcome)[["poutcome", "outreach", "converted", "overall_conv_pct", "conv_share_pct"]].to_string(index=False))
    print("\n--- TOUCHPOINT FATIGUE ---")
    print(pd.DataFrame(touchpoints)[["Touchpoint Bucket", "outreach", "converted", "overall_conv_pct"]].to_string(index=False))
    print("\n--- MONTHLY CAMPAIGN VOLUME VS CONVERSION ---")
    print(pd.DataFrame(months)[["month", "outreach", "outreach_share_pct", "converted", "overall_conv_pct"]].to_string(index=False))
    print("\n--- TOP & BOTTOM JOBS BY CONVERSION ---")
    print(pd.DataFrame(jobs).sort_values("overall_conv_pct", ascending=False)[["job", "outreach", "converted", "overall_conv_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
