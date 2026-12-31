# 📊 Marketing Funnel & Conversion Performance Analysis — `FUTURE_DS_03`

![Track](https://img.shields.io/badge/Track-Data%20Science%20%26%20Analytics-1E3A5F?style=flat-square)
![Future Interns](https://img.shields.io/badge/Future%20Interns-Task%203-0D9488?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.13%20%7C%20Pandas%20%7C%20Matplotlib-2563EB?style=flat-square)
![Dashboard](https://img.shields.io/badge/Dashboard-Interactive%20HTML%20%2B%20Chart.js-D97706?style=flat-square)

An end-to-end **marketing & growth analytics** project analyzing **41,176 campaign prospects** (`105,735` outbound touchpoints, `4,639` conversions) from the **UCI Bank Marketing** dataset. Built for **Future Interns — Data Science & Analytics Track (Task 3)** to diagnose funnel drop-offs, evaluate channel/timing efficiency, and model conversion lift.

---

## 💡 Headline Funnel Insights

| Finding | Key Metric | Business Impact |
|---|---|---|
| **1. 4-Stage Funnel** | `41,176 → 28,689 → 13,122 → 4,639` | **`11.27%`** overall conversion; steepest drops at Qual (`54.3%`) & Close (`64.7%`) |
| **2. Channel Gap** | Cellular **`14.74%`** vs. Tel **`5.23%`** | Cellular converts **`2.82×`** better and drives `83.0%` of all conversions |
| **3. Timing Mismatch** | May = `33.4%` vol at **`6.44%`** conv | **Mar (`50.6%`), Dec (`48.9%`), Sep (`44.9%`), Oct (`43.9%`)** get only `4.9%` of volume |
| **4. Touchpoint Fatigue** | `1 call` (`13.0%`) → `6+` (`5.5%`) | **`28,043` calls** (`26.5%` of total) wasted above a 3-call cap |
| **5. Warm Retargeting** | Prior win = **`65.11%`** conv | **`7.4×`** higher than cold prospects (`8.83%`) |
| **6. Optimization Lift** | Channel + Timing reallocation | **`+940` extra conversions (`+20.3%` lift)** with **zero extra budget** |

---

## 🖥️ Interactive Funnel Dashboard

👉 **Live Dashboard:** **https://shreyachawla56.github.io/FUTURE_DS_03/dashboard/** *(or open `dashboard/index.html` locally)*

- **6 live KPI cards** cross-filtered by **Channel · Month · Prior Outcome · Audience Job** across all `41,176` prospects
- **5 interactive tabs**: *Funnel Overview · Channels & Timing · Touchpoints & Segments · Funnel Lift Simulator · Optimization Playbook*
- **Real-time Funnel Lift Simulator**: adjust Telephone→Cellular shift (`0–80%`) and May→Peak reallocation (`0–60%`)

---

## 📈 Visual Analysis Previews

### 1. 4-Stage Funnel & Stage-to-Stage Drop-Off
![Funnel Overview and Drop-off](charts/01_funnel_overview_dropoff.png)

### 2. Channel Performance (Cellular vs. Telephone)
![Channel Performance](charts/02_channel_performance.png)

### 3. Monthly Outreach Volume vs. Conversion Efficiency
![Monthly Volume vs Conversion](charts/03_monthly_volume_vs_conversion.png)

### 4. Touchpoint Fatigue & Retargeting Lift
![Touchpoint Fatigue and Retargeting](charts/04_touchpoint_fatigue_and_retargeting.png)

### 5. The 2-Minute Engagement Gate & Audience Segments
![Duration Gate and Segments](charts/05_duration_gate_and_segments.png)

### 6. Age Cohorts & Funnel Optimization Lift
![Age and Optimization Lift](charts/06_age_and_optimization_lift.png)

---

## 📁 Repository Structure

```text
FUTURE_DS_03/
├── data/
│   ├── bank_marketing_raw.csv         # Raw UCI Bank Marketing dataset (41,188 rows)
│   ├── bank_marketing_cleaned.csv     # Deduplicated & funnel-tagged data (41,176 rows)
│   └── analysis_summary.json          # Exact funnel, channel, monthly, fatigue & lift stats
├── scripts/
│   ├── 01_clean_and_analyze.py        # Cleaning, 4-stage funnel & conversion analytics
│   ├── 02_generate_charts.py          # Generates 6 publication-grade 260 DPI PNG charts
│   ├── 03_build_dashboard.py          # Builds self-contained interactive HTML dashboard
│   └── 04_build_notebook.py           # Generates reproducible Jupyter Notebook
├── charts/                            # 6 executive PNG charts
├── dashboard/
│   └── index.html                     # Zero-server interactive funnel dashboard
├── reports/
│   └── EXECUTIVE_REPORT.md            # Full consulting report & optimization playbook
├── Marketing_Funnel_Analysis.ipynb    # Reproducible walkthrough notebook
├── LINKEDIN_POST.md                   # Ready-to-publish LinkedIn post
└── README.md
```

---

## ▶️ How to Reproduce

```bash
pip install pandas numpy matplotlib
python scripts/01_clean_and_analyze.py
python scripts/02_generate_charts.py
python scripts/03_build_dashboard.py
```

---

## 📚 Credits
- 📄 Full Report: **[`reports/EXECUTIVE_REPORT.md`](reports/EXECUTIVE_REPORT.md)**
- 🌐 Dataset: [Bank Marketing Campaign (UCI ML Repository)](https://archive.ics.uci.edu/dataset/222/bank+marketing)
- 🏢 Internship: [Future Interns](https://www.linkedin.com/company/future-interns/) — Data Science & Analytics Track (`FUTURE_DS_03`)
