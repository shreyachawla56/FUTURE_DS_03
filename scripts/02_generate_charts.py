"""
Generate 6 publication-grade 260 DPI executive charts for FUTURE_DS_03
(Marketing Funnel & Conversion Performance Analysis).
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"
CHART_DIR.mkdir(exist_ok=True)

NAVY = "#1E3A5F"
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#64748B"
DARK = "#0F172A"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.9,
    "axes.facecolor": "#FFFFFF",
    "figure.facecolor": LIGHT_BG,
    "grid.color": GRID,
    "grid.linestyle": "-",
    "grid.linewidth": 0.7,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "text.color": DARK,
    "axes.titleweight": "bold",
    "axes.titlesize": 12.5,
    "axes.labelsize": 10,
    "text.parse_math": False,
    "legend.frameon": True,
    "legend.facecolor": "#FFFFFF",
    "legend.edgecolor": GRID,
})


def add_footer(fig, text="Source: UCI Bank Marketing Campaign Dataset (n = 41,176 unique prospects, 4,639 conversions)  |  Future Interns — FUTURE_DS_03"):
    fig.text(0.02, 0.012, text, fontsize=8, color=SLATE, style="italic")


def style_axes(ax, axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=axis, alpha=0.85, zorder=0)
    ax.set_axisbelow(True)


def main() -> None:
    with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
        s = json.load(f)

    # ==================================================================
    # CHART 1: 4-Stage Marketing Funnel & Stage-to-Stage Drop-Off
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.8), gridspec_kw={"width_ratios": [1.25, 1.0]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.17, right=0.96, wspace=0.28)

    fs = pd.DataFrame(s["funnel_stages"]).iloc[::-1].reset_index(drop=True)
    fcols = [TEAL, BLUE, "#3B82F6", NAVY]
    bars = ax1.barh(fs["stage"], fs["count"], color=fcols, height=0.62, zorder=3)
    for bar, (_, row) in zip(bars, fs.iterrows()):
        ax1.text(row["count"] + 700, bar.get_y() + bar.get_height()/2,
                 f"{int(row['count']):,}  ({row['pct_of_top']:.1f}% of top)",
                 va="center", ha="left", fontsize=9.0, fontweight="bold", color=DARK)
    ax1.set_xlim(0, 52500)
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e3:.0f}K"))
    ax1.set_title("4-Stage Marketing & Sales Funnel", loc="left", pad=10)
    style_axes(ax1, "x")

    # Right: Step-by-step Drop-off %
    steps = ["Outreach →\nEngaged (≥2m)", "Engaged →\nQualified (≥5m)", "Qualified →\nConverted"]
    drop_vals = [s["funnel_stages"][1]["drop_off_pct"], s["funnel_stages"][2]["drop_off_pct"], s["funnel_stages"][3]["drop_off_pct"]]
    drop_cnts = [s["funnel_stages"][1]["drop_off_count"], s["funnel_stages"][2]["drop_off_count"], s["funnel_stages"][3]["drop_off_count"]]
    b2 = ax2.bar(steps, drop_vals, color=[AMBER, CORAL, CORAL], width=0.52, zorder=3)
    for bar, v, c in zip(b2, drop_vals, drop_cnts):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 1.5, f"{v:.1f}%\n(-{c:,} leads)",
                 ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=DARK)
    ax2.set_ylim(0, 78)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Stage-to-Stage Drop-Off Rate (%)", loc="left", pad=10)
    style_axes(ax2, "y")

    fig.suptitle(
        "Funnel Overview: 11.3% Overall Conversion — Biggest Drop-Offs at Qualification & Close",
        fontsize=15.0, fontweight="bold", x=0.04, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.04, 0.900,
        "Of 41,176 prospects, 69.7% engage ≥2 min, 31.9% reach high intent (≥5 min / warm), and 11.3% (4,639) convert.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "01_funnel_overview_dropoff.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 2: Channel Performance (Cellular vs Telephone)
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.8), gridspec_kw={"width_ratios": [1.0, 1.2]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.06, right=0.96, wspace=0.28)

    ch = pd.DataFrame(s["channels"])
    b_ch = ax1.bar(ch["contact"].str.title(), ch["overall_conv_pct"], color=[TEAL, CORAL], width=0.48, zorder=3)
    for bar, (_, row) in zip(b_ch, ch.iterrows()):
        ax1.text(bar.get_x() + bar.get_width()/2, row["overall_conv_pct"] + 0.4,
                 f"{row['overall_conv_pct']:.2f}%\n({int(row['converted']):,} / {int(row['outreach']):,})",
                 ha="center", va="bottom", fontsize=9.0, fontweight="bold", color=DARK)
    ax1.set_ylim(0, 18.5)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_title("Overall Conversion Rate by Channel", loc="left", pad=10)
    style_axes(ax1, "y")

    # Right: Stage-by-stage funnel comparison (% of top)
    stages_lbl = ["Outreach", "Engaged (≥2m)", "Qualified (≥5m)", "Converted"]
    x = np.arange(len(stages_lbl))
    w = 0.34
    cell_row = ch[ch["contact"] == "cellular"].iloc[0]
    tel_row = ch[ch["contact"] == "telephone"].iloc[0]
    cell_pcts = [100.0, cell_row["engaged"]/cell_row["outreach"]*100, cell_row["qualified"]/cell_row["outreach"]*100, cell_row["overall_conv_pct"]]
    tel_pcts = [100.0, tel_row["engaged"]/tel_row["outreach"]*100, tel_row["qualified"]/tel_row["outreach"]*100, tel_row["overall_conv_pct"]]

    ax2.bar(x - w/2, cell_pcts, w, color=TEAL, label="Cellular (Mobile)", zorder=3)
    ax2.bar(x + w/2, tel_pcts, w, color=SLATE, label="Telephone (Landline)", zorder=3)
    for i, (cv, tv) in enumerate(zip(cell_pcts, tel_pcts)):
        ax2.text(i - w/2, cv + 1.5, f"{cv:.1f}%", ha="center", fontsize=8.3, fontweight="bold", color=TEAL)
        ax2.text(i + w/2, tv + 1.5, f"{tv:.1f}%", ha="center", fontsize=8.3, fontweight="bold", color=SLATE)
    ax2.set_xticks(x)
    ax2.set_xticklabels(stages_lbl, fontsize=9.2, fontweight="bold")
    ax2.set_ylim(0, 114)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Funnel Survival by Channel (% of Outreach)", loc="left", pad=10)
    ax2.legend(loc="upper right", fontsize=8.8)
    style_axes(ax2, "y")

    fig.suptitle(
        "Cellular Outperforms Telephone by 2.8× (14.74% vs. 5.23% Conversion)",
        fontsize=15.0, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "Cellular delivers 83.0% of all conversions (3,852 / 4,639); shifting 30% of Telephone volume to Cellular adds ~429 conversions.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "02_channel_performance.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 3: Monthly Volume vs Conversion Mismatch
    # ==================================================================
    fig, ax1 = plt.subplots(figsize=(15.0, 5.8))
    fig.subplots_adjust(top=0.80, bottom=0.14, left=0.06, right=0.92)

    mo = pd.DataFrame(s["months"])
    mx = np.arange(len(mo))
    bcols = [CORAL if m == "may" else (TEAL if c >= 40 else NAVY) for m, c in zip(mo["month"], mo["overall_conv_pct"])]
    bars = ax1.bar(mx, mo["outreach"], color=bcols, width=0.58, alpha=0.88, label="Outreach Volume (Prospects)", zorder=3)
    for i, row in mo.iterrows():
        ax1.text(i, row["outreach"] + 250, f"{row['outreach']/1e3:.1f}K\n({row['outreach_share_pct']:.1f}%)",
                 ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=DARK)

    ax1.set_xticks(mx)
    ax1.set_xticklabels(mo["month"].str.upper(), fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0, 16200)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e3:.0f}K"))
    ax1.set_ylabel("Outreach Volume (Prospects)")
    style_axes(ax1, "y")

    ax2 = ax1.twinx()
    ax2.plot(mx, mo["overall_conv_pct"], color=AMBER, marker="o", lw=2.6, markersize=7, markeredgecolor="#FFFFFF", label="Conversion Rate %", zorder=5)
    for i, v in enumerate(mo["overall_conv_pct"]):
        ax2.text(i, v + 2.2, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=AMBER,
                 bbox=dict(boxstyle="round,pad=0.16", fc="#FFFFFF", ec=AMBER, lw=0.7))
    ax2.set_ylim(0, 62)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_ylabel("Conversion Rate (%)", color=AMBER)
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.tick_params(axis="y", colors=AMBER)

    ax1.set_title("Monthly Outreach Volume vs. Conversion Efficiency", loc="left", pad=10)
    ax1.legend(handles=[
        Patch(facecolor=CORAL, label="May (33.4% of volume, 6.4% conv)"),
        Patch(facecolor=TEAL, label="High-Efficiency Months (Mar/Sep/Oct/Dec: 44–51% conv)"),
        Patch(facecolor=NAVY, label="Other Months"),
    ], loc="upper right", fontsize=8.5)

    fig.suptitle(
        "The Timing Mismatch: May Gets 33.4% of Outreach at 6.4% Conv, While Mar/Sep/Oct/Dec Hit 44–51%",
        fontsize=14.8, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "High-converting spring/fall windows (Mar, Sep, Oct, Dec) receive only 4.9% of total campaign volume — massive reallocation upside.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "03_monthly_volume_vs_conversion.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 4: Touchpoint Fatigue & Prior Campaign Retargeting
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.8), gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.06, right=0.96, wspace=0.28)

    tp = pd.DataFrame(s["touchpoints"])
    tcols = [TEAL, BLUE, BLUE, AMBER, CORAL]
    b_tp = ax1.bar(tp["Touchpoint Bucket"], tp["overall_conv_pct"], color=tcols, width=0.56, zorder=3)
    for bar, (_, row) in zip(b_tp, tp.iterrows()):
        ax1.text(bar.get_x() + bar.get_width()/2, row["overall_conv_pct"] + 0.35,
                 f"{row['overall_conv_pct']:.2f}%\n(n={int(row['outreach']):,})",
                 ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=DARK)
    ax1.axvline(2.5, color=CORAL, lw=1.6, linestyle=":", zorder=2)
    ax1.text(2.6, 14.3, "Recommended\n3-Call Cap\n(28K excess calls)", fontsize=8.3, fontweight="bold", color=CORAL, va="top")
    ax1.set_ylim(0, 16.5)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_title("Touchpoint Fatigue: Conversion by Call Count", loc="left", pad=10)
    style_axes(ax1, "y")

    # Right: Retargeting (poutcome)
    po = pd.DataFrame(s["poutcome"]).sort_values("overall_conv_pct", ascending=False)
    labels_po = [p.title() + ("\n(Warm Win)" if p=="success" else "\n(Prior Attempt)" if p=="failure" else "\n(Cold Prospect)") for p in po["poutcome"]]
    b_po = ax2.bar(labels_po, po["overall_conv_pct"], color=[TEAL, BLUE, SLATE], width=0.52, zorder=3)
    for bar, (_, row) in zip(b_po, po.iterrows()):
        ax2.text(bar.get_x() + bar.get_width()/2, row["overall_conv_pct"] + 1.4,
                 f"{row['overall_conv_pct']:.1f}%\n({int(row['converted']):,} / {int(row['outreach']):,})",
                 ha="center", va="bottom", fontsize=8.6, fontweight="bold", color=DARK)
    ax2.set_ylim(0, 78)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Retargeting Lift: Conversion by Prior Outcome", loc="left", pad=10)
    style_axes(ax2, "y")

    fig.suptitle(
        "Stop Over-Calling & Double Down on Retargeting: 6+ Calls Drop to 5.5%, Prior Wins Hit 65.1%",
        fontsize=14.8, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "28,043 excess calls (>3 per lead) yield diminishing returns (5.5% at 6+ calls vs 13.0% on call #1); warm retargeting converts 7.4× cold leads.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "04_touchpoint_fatigue_and_retargeting.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 5: Call Duration Threshold & Audience Segments (Jobs)
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.2), gridspec_kw={"width_ratios": [1.0, 1.25]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.06, right=0.96, wspace=0.32)

    dur = pd.DataFrame(s["durations"])
    dcols = [CORAL, CORAL, AMBER, BLUE, TEAL]
    b_du = ax1.bar(dur["Duration Bucket"], dur["overall_conv_pct"], color=dcols, width=0.56, zorder=3)
    for bar, (_, row) in zip(b_du, dur.iterrows()):
        ax1.text(bar.get_x() + bar.get_width()/2, row["overall_conv_pct"] + 1.1,
                 f"{row['overall_conv_pct']:.1f}%\n(n={int(row['outreach']):,})",
                 ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=DARK)
    ax1.set_ylim(0, 58)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_title("Conversion Rate by Pitch Duration", loc="left", pad=10)
    style_axes(ax1, "y")

    # Right: Job segments
    jb = pd.DataFrame(s["jobs"]).sort_values("overall_conv_pct", ascending=True)
    jcols = [TEAL if c >= 15 else (BLUE if c >= 11 else (AMBER if c >= 9 else CORAL)) for c in jb["overall_conv_pct"]]
    b_jb = ax2.barh(jb["job"].str.title(), jb["overall_conv_pct"], color=jcols, height=0.68, zorder=3)
    for bar, (_, row) in zip(b_jb, jb.iterrows()):
        ax2.text(row["overall_conv_pct"] + 0.5, bar.get_y() + bar.get_height()/2,
                 f"{row['overall_conv_pct']:.1f}%  ({int(row['converted']):,} / {int(row['outreach']):,})",
                 va="center", ha="left", fontsize=8.0, fontweight="bold", color=DARK)
    ax2.set_xlim(0, 41)
    ax2.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Conversion Rate by Audience Segment (Job)", loc="left", pad=10)
    style_axes(ax2, "x")

    fig.suptitle(
        "The 2-Minute Engagement Gate & High-Intent Personas: Students (31.4%) & Retired (25.3%)",
        fontsize=14.8, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "Calls under 2 minutes convert at <2.4% vs 48.2% at 10+ min; Students & Retired convert 4× higher than Blue-Collar (6.9%).",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "05_duration_gate_and_segments.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 6: Optimization Playbook Impact (Channel + Timing + Cap)
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.8), gridspec_kw={"width_ratios": [1.0, 1.15]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.06, right=0.96, wspace=0.28)

    # Age groups
    ag = pd.DataFrame(s["ages"])
    b_ag = ax1.bar(ag["Age Group"], ag["overall_conv_pct"], color=[TEAL, BLUE, SLATE, SLATE, TEAL], width=0.55, zorder=3)
    for bar, (_, row) in zip(b_ag, ag.iterrows()):
        ax1.text(bar.get_x() + bar.get_width()/2, row["overall_conv_pct"] + 0.5,
                 f"{row['overall_conv_pct']:.1f}%\n(n={int(row['outreach']):,})",
                 ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=DARK)
    ax1.set_ylim(0, 26)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax1.set_title("Conversion Rate by Age Cohort", loc="left", pad=10)
    style_axes(ax1, "y")

    # Right: Modeled Conversion Lift from Optimization Levers
    levers = [
        "Baseline\nConversions",
        "+Shift 30% Tel\n→ Cellular",
        "+Reallocate 20%\nMay → Peak Mos",
        "Combined\nOptimized Funnel",
    ]
    base_c = s["kpis"]["converted_customers"]
    shift_c = s["kpis"]["shift_30_tel_to_cell_extra_conv"]
    # Reallocate 20% of May outreach (2,753) from 6.44% to conservative 25% peak-window avg
    may_gain = int(round(13767 * 0.20 * (0.25 - 0.0644)))
    vals_l = [base_c, base_c + shift_c, base_c + may_gain, base_c + shift_c + may_gain]
    lcols = [SLATE, BLUE, AMBER, TEAL]
    b_l = ax2.bar(levers, vals_l, color=lcols, width=0.54, zorder=3)
    for i, (bar, v) in enumerate(zip(b_l, vals_l)):
        extra = f"\n(+{v-base_c:,} | +{(v-base_c)/base_c*100:.1f}%)" if i > 0 else "\n(11.27% conv)"
        ax2.text(bar.get_x() + bar.get_width()/2, v + 110, f"{v:,}{extra}",
                 ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=DARK)
    ax2.set_ylim(0, 6600)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax2.set_title("Modeled Conversion Lift (Illustrative Scenarios)", loc="left", pad=10)
    style_axes(ax2, "y")

    fig.suptitle(
        "Funnel Optimization Upside: +940 Extra Conversions (+20.3%) Without Increasing Budget",
        fontsize=14.8, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.900,
        "Shifting 30% of Telephone to Cellular (+429) and 20% of May outreach to peak windows (+511) lifts overall conversion from 11.3% → 13.6%.",
        fontsize=10.2, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "06_age_and_optimization_lift.png", dpi=260)
    plt.close(fig)

    print("Generated all 6 Task 3 funnel charts in:", CHART_DIR)
    for p in sorted(CHART_DIR.glob("*.png")):
        print(f"  - {p.name} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
