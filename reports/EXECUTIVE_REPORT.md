# Executive Marketing Funnel & Conversion Performance Report
**Project:** `FUTURE_DS_03` — Marketing Funnel & Conversion Performance Analysis  
**Dataset:** UCI Bank Marketing Campaign (`41,188` raw → `41,176` unique prospects · `4,639` conversions)  
**Prepared for:** Growth, Marketing, Sales Ops & Executive Leadership  
**Track:** Data Science & Analytics — Future Interns

---

## 1. Executive Summary

Across **41,176 unique campaign prospects** and **105,735 outbound touchpoints**, the marketing funnel converted **4,639 customers (11.27% overall conversion rate)**. Funnel diagnostics reveal that conversion is constrained not by lack of outreach volume, but by **channel, timing, and touchpoint misallocation**:

1. **Channel Gap (`2.82×`):** **Cellular** converts at **14.74%** (`3,852 / 26,135`), nearly **3×** higher than **Telephone** (**5.23%**, `787 / 15,041`).
2. **Severe Timing Mismatch:** **May** absorbs **33.43% of all outreach (`13,767` prospects)** yet converts at only **6.44%** (the worst month). Meanwhile, **Mar (`50.55%`), Dec (`48.90%`), Sep (`44.91%`), and Oct (`43.93%`)** receive just **4.89%** of total volume.
3. **Touchpoint Fatigue:** Conversion peaks on **Call #1 (`13.04%`)** and plunges to **`5.49%` at `6+` calls**. **`28,043` calls (26.5% of all touchpoints)** were spent beyond a 3-call cap.
4. **Retargeting Goldmine:** Prospects with a **prior campaign win (`poutcome = success`)** convert at **`65.11%`** — **7.4×** higher than cold prospects (**`8.83%`**).

> **Headline Opportunity:** Shifting **30% of Telephone outreach to Cellular** (`+429` conversions) and reallocating **20% of May volume to peak spring/fall windows** (`+511` conversions) is modeled to deliver **+940 incremental conversions (+20.3% lift)** — lifting overall funnel conversion from **11.27% → 13.55%** with **zero additional outreach budget**.

---

## 2. 4-Stage Funnel & Drop-Off Scorecard

| Funnel Stage | Prospects | % of Top | Step Conversion % | Stage Drop-Off | Drop-Off % |
|---|---:|---:|---:|---:|---:|
| **1. Targeted Outreach** | `41,176` | `100.00%` | `100.00%` | `0` | `0.00%` |
| **2. Engaged Leads (`≥2 min` / Warm)** | `28,689` | `69.67%` | `69.67%` | `−12,487` | `30.33%` |
| **3. Qualified Intent (`≥5 min` / Prior Win)** | `13,122` | `31.87%` | `45.74%` | `−15,567` | `54.26%` |
| **4. Converted Customers** | `4,639` | **`11.27%`** | `35.35%` | `−8,483` | **`64.65%`** |

- **The 2-Minute Engagement Gate (`charts/05`):** Calls under 1 minute convert at `0.0%`, 1–2 min at `2.4%`, 2–5 min at `11.1%`, 5–10 min at `30.5%`, and 10+ min at **`48.2%`**.

---

## 3. Channel, Timing, Touchpoint & Segment Breakdown

### 3.1 Channel Performance (`charts/02_channel_performance.png`)
| Channel | Outreach | Engaged (`≥2m`) | Qualified (`≥5m`) | Converted | Engagement % | Overall Conv % |
|---|---:|---:|---:|---:|---:|---:|
| **Cellular** | `26,135` | `18,472` | `9,056` | `3,852` | `70.68%` | **`14.74%`** |
| **Telephone** | `15,041` | `10,217` | `4,066` | `787` | `67.93%` | **`5.23%`** |

### 3.2 Monthly Volume vs. Conversion (`charts/03_monthly_volume_vs_conversion.png`)
- **Lowest-efficiency volume sink:** **May** (`13,767` outreach = `33.43%` of volume, **`6.44%`** conversion).
- **Highest-efficiency windows:** **Mar** (`50.55%`), **Dec** (`48.90%`), **Sep** (`44.91%`), **Oct** (`43.93%`), **Apr** (`20.49%`).

### 3.3 Touchpoint Fatigue & Retargeting (`charts/04_touchpoint_fatigue_and_retargeting.png`)
- **Touchpoints:** `1 call` (`13.04%`) → `2 calls` (`11.46%`) → `3 calls` (`10.75%`) → `4–5 calls` (`8.68%`) → `6+ calls` (`5.49%`).
- **Retargeting (`poutcome`):** `success` (**`65.11%`**), `failure` (`14.23%`), `nonexistent` (`8.83%`).

### 3.4 Audience Personas (`charts/05_duration_gate_and_segments.png`)
- **Top Converting Jobs:** **Student (`31.43%`)**, **Retired (`25.26%`)**, **Unemployed (`14.20%`)**, **Admin (`12.97%`)**.
- **Lowest Converting Jobs:** **Blue-Collar (`6.90%`)**, **Services (`8.14%`)**, **Entrepreneur (`8.52%`)**.
- **Age Cohorts:** U-shaped — **17–25 (`20.9%`)** and **56+ (`20.1%`)** convert ~2× higher than **36–45 (`9.3%`)** and **46–55 (`8.9%`)**.

---

## 4. Prioritized Conversion Optimization Playbook

| Priority | Action | Timeline | Expected Impact |
|---|---|---|---|
| **P1 · Immediate** | **Enforce a 3-Call Touchpoint Cap** across outbound reps | `0–14 days` | Frees **`28,043` wasted calls** for high-intent leads |
| **P2 · Immediate** | **Shift 30% of Telephone Outreach → Cellular** | `0–30 days` | **`+429` incremental conversions** (`2.8×` channel lift) |
| **P3 · High ROI** | **Reallocate 20% of May Volume → Mar/Sep/Oct/Dec** | `Next cycle` | **`+511` incremental conversions** (`11.3% → 13.6%` conv) |
| **P4 · Sales Enablement** | **Dedicated Warm Retargeting Queue + 90-Sec Hook Script** | `30–60 days` | Captures **`65.1%`** win rate on prior wins & lifts `≥2m` gate |

---

## 5. Data Cleaning & Limitations
- **Cleaning:** Removed `12` exact duplicate rows (`41,188 → 41,176`); preserved explicit `'unknown'` labels (e.g., `default = unknown` at `20.9%`) to prevent selection bias.
- **Limitations:** Call `duration` is only observed post-call, so the 2-minute/5-minute funnel stages serve as behavioral engagement proxies rather than pre-call predictors; optimization lift estimates assume sufficient peak-window lead capacity.
