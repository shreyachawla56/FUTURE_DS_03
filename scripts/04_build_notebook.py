"""Generate a reproducible Jupyter Notebook (.ipynb) for FUTURE_DS_03."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def md(t: str):
    return {"cell_type": "markdown", "metadata": {}, "source": t.splitlines(keepends=True)}

def code(t: str):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": t.splitlines(keepends=True)}

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.13"},
    },
    "cells": [
        md("""# Marketing Funnel & Conversion Performance Analysis (`FUTURE_DS_03`)
**Future Interns | Data Science & Analytics Track — Task 3**

End-to-end funnel analysis of **41,176** campaign prospects (`105,735` outbound calls):
1. Cleaning & deduplicating (`41,188 → 41,176` rows)
2. 4-Stage Funnel & Stage-to-Stage Drop-Off
3. Channel Performance (`cellular` vs `telephone`)
4. Monthly Timing Mismatch (`May` vs `Mar/Sep/Oct/Dec`)
5. Touchpoint Fatigue (`3-call cap`) & Retargeting (`poutcome = success`)"""),
        code("""import pandas as pd
df = pd.read_csv("data/bank_marketing_cleaned.csv")
print(f"Prospects: {len(df):,} | Conversions: {df['Converted'].sum():,} ({df['Converted'].mean()*100:.2f}%)")
for col in ["Stage_1_Outreach", "Stage_2_Engaged", "Stage_3_Qualified", "Stage_4_Converted"]:
    print(f"  {col}: {df[col].sum():,} ({df[col].mean()*100:.2f}%)")"""),
        md("## 1. Channel & Prior Outcome Conversion"),
        code("""display(df.groupby("contact").agg(Outreach=("Converted","count"), Converted=("Converted","sum"), Conv_Pct=("Converted", lambda s: round(s.mean()*100,2))))
display(df.groupby("poutcome").agg(Outreach=("Converted","count"), Converted=("Converted","sum"), Conv_Pct=("Converted", lambda s: round(s.mean()*100,2))))"""),
        md("## 2. Monthly Volume vs Conversion & Touchpoint Fatigue"),
        code("""month_order = ["mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
display(df.groupby("month").agg(Outreach=("Converted","count"), Conv_Pct=("Converted", lambda s: round(s.mean()*100,2))).reindex(month_order))
touch_order = ["1 call","2 calls","3 calls","4–5 calls","6+ calls"]
display(df.groupby("Touchpoint Bucket").agg(Outreach=("Converted","count"), Conv_Pct=("Converted", lambda s: round(s.mean()*100,2))).reindex(touch_order))"""),
        md("## 3. Executive Summary\nSee `dashboard/index.html` for the interactive cross-filtered funnel dashboard and `reports/EXECUTIVE_REPORT.md` for the full optimization playbook."),
    ],
}

out = ROOT / "Marketing_Funnel_Analysis.ipynb"
out.write_text(json.dumps(nb, indent=2), encoding="utf-8")
print(f"Wrote notebook: {out} ({out.stat().st_size / 1024:.1f} KB)")
