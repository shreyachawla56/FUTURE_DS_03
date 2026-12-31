"""
Build the interactive client-ready Marketing Funnel & Conversion Dashboard
(dashboard/index.html) for FUTURE_DS_03.
Aggregates 41,176 prospects into exact weighted multi-dimensional cells so
cross-filtering by Channel, Month, Prior Outcome, and Audience Segment is
100% exact and instantaneous in any browser.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DASH_DIR = ROOT / "dashboard"
DASH_DIR.mkdir(exist_ok=True)


def main() -> None:
    df = pd.read_csv(DATA_DIR / "bank_marketing_cleaned.csv")
    with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
        s = json.load(f)

    channels = ["cellular", "telephone"]
    months = ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    poutcomes = ["nonexistent", "failure", "success"]
    touches = ["1 call", "2 calls", "3 calls", "4–5 calls", "6+ calls"]
    jobs = sorted(df["job"].unique().tolist())

    chm = {v: i for i, v in enumerate(channels)}
    mm = {v: i for i, v in enumerate(months)}
    pm = {v: i for i, v in enumerate(poutcomes)}
    tm = {v: i for i, v in enumerate(touches)}
    jm = {v: i for i, v in enumerate(jobs)}

    g = (
        df.groupby(["contact", "month", "poutcome", "Touchpoint Bucket", "job"])
        .agg(
            n=("Stage_1_Outreach", "sum"),
            eng=("Stage_2_Engaged", "sum"),
            qual=("Stage_3_Qualified", "sum"),
            conv=("Stage_4_Converted", "sum"),
            calls=("campaign", "sum"),
            dur=("duration", "sum"),
        )
        .reset_index()
    )

    # [chIdx, moIdx, poIdx, touchIdx, jobIdx, n, eng, qual, conv, calls, dur]
    cells = [
        [chm[c], mm[m], pm[p], tm[t], jm[j], int(n), int(e), int(q), int(cv), int(ca), int(du)]
        for c, m, p, t, j, n, e, q, cv, ca, du in zip(
            g["contact"], g["month"], g["poutcome"], g["Touchpoint Bucket"], g["job"],
            g["n"], g["eng"], g["qual"], g["conv"], g["calls"], g["dur"]
        )
    ]

    payload = {
        "channels": channels,
        "months": months,
        "poutcomes": poutcomes,
        "touches": touches,
        "jobs": jobs,
        "cells": cells,
        "ages": s["ages"],
        "durations": s["durations"],
    }
    data_json = json.dumps(payload, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Marketing Funnel &amp; Conversion Dashboard | FUTURE_DS_03</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
  :root {{
    --bg: #F1F5F9; --surface: #FFFFFF; --surface-alt: #F8FAFC; --border: #E2E8F0;
    --text: #0F172A; --muted: #64748B; --navy: #1E3A5F; --blue: #2563EB;
    --teal: #0D9488; --teal-soft: #CCFBF1; --amber: #D97706; --amber-soft: #FEF3C7;
    --coral: #DC2626; --coral-soft: #FEE2E2;
    --shadow: 0 1px 3px rgba(15,23,42,0.06), 0 1px 2px rgba(15,23,42,0.04); --radius: 12px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
  .header {{ background: linear-gradient(135deg, #0F172A 0%, #1E3A5F 100%); color: #fff; padding: 18px 28px; position: sticky; top: 0; z-index: 40; box-shadow: 0 4px 16px rgba(15,23,42,0.18); }}
  .header-inner {{ max-width: 1400px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; }}
  .brand-title {{ display: flex; align-items: center; gap: 12px; }}
  .brand-badge {{ background: var(--teal); color: #fff; font-size: 11px; font-weight: 700; letter-spacing: 0.06em; padding: 4px 9px; border-radius: 6px; }}
  .brand-title h1 {{ font-size: 19px; font-weight: 700; letter-spacing: -0.02em; }}
  .brand-sub {{ font-size: 12.5px; color: #CBD5E1; margin-top: 2px; }}
  .filters {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
  .filter-group {{ display: flex; flex-direction: column; gap: 2px; }}
  .filter-group label {{ font-size: 10px; text-transform: uppercase; letter-spacing: 0.06em; color: #94A3B8; font-weight: 600; }}
  .filter-group select {{ background: rgba(255,255,255,0.12); color: #fff; border: 1px solid rgba(255,255,255,0.22); border-radius: 7px; padding: 6px 10px; font-size: 12.5px; font-family: inherit; cursor: pointer; min-width: 122px; outline: none; }}
  .filter-group select option {{ color: var(--text); background: #fff; }}
  .btn-reset {{ margin-top: 14px; background: rgba(255,255,255,0.1); color: #E2E8F0; border: 1px solid rgba(255,255,255,0.24); border-radius: 7px; padding: 6px 12px; font-size: 12px; font-weight: 600; cursor: pointer; }}
  .btn-reset:hover {{ background: rgba(255,255,255,0.22); color: #fff; }}
  .tabs-wrap {{ background: var(--surface); border-bottom: 1px solid var(--border); }}
  .tabs {{ max-width: 1400px; margin: 0 auto; padding: 0 28px; display: flex; gap: 4px; overflow-x: auto; }}
  .tab-btn {{ background: transparent; border: none; border-bottom: 3px solid transparent; padding: 13px 16px; font-size: 13.5px; font-weight: 600; color: var(--muted); cursor: pointer; white-space: nowrap; }}
  .tab-btn:hover {{ color: var(--navy); }}
  .tab-btn.active {{ color: var(--navy); border-bottom-color: var(--teal); }}
  .container {{ max-width: 1400px; margin: 22px auto 40px; padding: 0 28px; }}
  .filter-status {{ font-size: 12.5px; color: var(--muted); margin-bottom: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; }}
  .pill {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 600; }}
  .pill-teal {{ background: var(--teal-soft); color: #0F766E; }}
  .pill-amber {{ background: var(--amber-soft); color: #B45309; }}
  .pill-coral {{ background: var(--coral-soft); color: #B91C1C; }}
  .pill-slate {{ background: #E2E8F0; color: #334155; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 14px; margin-bottom: 20px; }}
  @media (max-width: 1200px) {{ .kpi-grid {{ grid-template-columns: repeat(3, 1fr); }} }}
  @media (max-width: 680px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  .kpi-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 15px 16px; box-shadow: var(--shadow); position: relative; overflow: hidden; }}
  .kpi-card::before {{ content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px; background: var(--navy); }}
  .kpi-card.teal::before {{ background: var(--teal); }}
  .kpi-card.amber::before {{ background: var(--amber); }}
  .kpi-card.coral::before {{ background: var(--coral); }}
  .kpi-card.blue::before {{ background: var(--blue); }}
  .kpi-label {{ font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }}
  .kpi-value {{ font-size: 24px; font-weight: 800; color: var(--text); margin: 5px 0 3px; font-variant-numeric: tabular-nums; }}
  .kpi-sub {{ font-size: 11.5px; color: var(--muted); font-weight: 500; }}
  .grid-equal {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }}
  @media (max-width: 1024px) {{ .grid-equal {{ grid-template-columns: 1fr; }} }}
  .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px 20px; box-shadow: var(--shadow); }}
  .card-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 14px; }}
  .card-title {{ font-size: 14.5px; font-weight: 700; color: var(--text); }}
  .card-sub {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .chart-box {{ position: relative; height: 295px; width: 100%; }}
  .table-wrap {{ overflow-x: auto; border: 1px solid var(--border); border-radius: 8px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th {{ background: var(--surface-alt); color: var(--muted); font-weight: 700; text-transform: uppercase; font-size: 10.5px; letter-spacing: 0.04em; padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border); }}
  th.num, td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  td {{ padding: 9px 12px; border-bottom: 1px solid #F1F5F9; }}
  .pos {{ color: #0F766E; font-weight: 600; }}
  .neg {{ color: #DC2626; font-weight: 700; }}
  .warn {{ color: #B45309; font-weight: 600; }}
  .sim-controls {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; background: var(--surface-alt); border: 1px solid var(--border); border-radius: 10px; padding: 16px 20px; margin-bottom: 18px; }}
  @media (max-width: 760px) {{ .sim-controls {{ grid-template-columns: 1fr; }} }}
  .slider-label {{ display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; margin-bottom: 6px; }}
  .slider-val {{ color: var(--teal); font-weight: 800; }}
  input[type=range] {{ width: 100%; accent-color: var(--teal); cursor: pointer; }}
  .sim-kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 16px; }}
  @media (max-width: 820px) {{ .sim-kpi-row {{ grid-template-columns: repeat(2, 1fr); }} }}
  .insight-card {{ background: var(--surface); border: 1px solid var(--border); border-left: 4px solid var(--navy); border-radius: 10px; padding: 16px 18px; box-shadow: var(--shadow); }}
  .insight-card.coral {{ border-left-color: var(--coral); }}
  .insight-card.teal {{ border-left-color: var(--teal); }}
  .insight-card.amber {{ border-left-color: var(--amber); }}
  .insight-card h3 {{ font-size: 14px; font-weight: 700; margin-bottom: 6px; }}
  .insight-card p {{ font-size: 13px; color: #334155; }}
  .rec-meta {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }}
  .callout-note {{ background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E3A8A; border-radius: 8px; padding: 11px 14px; font-size: 12.5px; margin-bottom: 16px; }}
  .tab-panel {{ display: none; }}
  .tab-panel.active {{ display: block; }}
  .footer {{ text-align: center; padding: 20px 28px 30px; font-size: 12px; color: var(--muted); border-top: 1px solid var(--border); background: var(--surface); }}
</style>
</head>
<body>

<header class="header">
  <div class="header-inner">
    <div>
      <div class="brand-title">
        <span class="brand-badge">FUTURE_DS_03</span>
        <h1>Marketing Funnel &amp; Conversion Dashboard</h1>
      </div>
      <div class="brand-sub">Growth &amp; Funnel Analytics · UCI Bank Marketing Campaign (n = 41,176 prospects · 4,639 conversions)</div>
    </div>
    <div class="filters">
      <div class="filter-group"><label for="fChannel">Channel</label><select id="fChannel"><option value="ALL">All Channels</option></select></div>
      <div class="filter-group"><label for="fMonth">Month</label><select id="fMonth"><option value="ALL">All Months</option></select></div>
      <div class="filter-group"><label for="fPoutcome">Prior Outcome</label><select id="fPoutcome"><option value="ALL">All Leads</option></select></div>
      <div class="filter-group"><label for="fJob">Audience Job</label><select id="fJob"><option value="ALL">All Segments</option></select></div>
      <button class="btn-reset" id="btnReset">Reset Filters</button>
    </div>
  </div>
</header>

<div class="tabs-wrap">
  <nav class="tabs">
    <button class="tab-btn active" data-tab="overview">Funnel Overview</button>
    <button class="tab-btn" data-tab="channels">Channels &amp; Timing</button>
    <button class="tab-btn" data-tab="segments">Touchpoints &amp; Segments</button>
    <button class="tab-btn" data-tab="simulator">Funnel Lift Simulator</button>
    <button class="tab-btn" data-tab="playbook">Optimization Playbook</button>
  </nav>
</div>

<main class="container">
  <div class="filter-status">
    <div id="sliceSummary">Showing all <strong>41,176</strong> prospects.</div>
    <div><span class="pill pill-teal">Interactive Cross-Filtered · Exact Funnel Counts</span></div>
  </div>

  <section class="kpi-grid">
    <div class="kpi-card"><div class="kpi-label">Targeted Outreach</div><div class="kpi-value" id="kS1">0</div><div class="kpi-sub" id="kS1Sub">Total calls: 0</div></div>
    <div class="kpi-card blue"><div class="kpi-label">Engaged Leads (≥2m)</div><div class="kpi-value" id="kS2">0</div><div class="kpi-sub" id="kS2Sub">Rate: 0.0%</div></div>
    <div class="kpi-card amber"><div class="kpi-label">Qualified Intent</div><div class="kpi-value" id="kS3">0</div><div class="kpi-sub" id="kS3Sub">Of engaged: 0.0%</div></div>
    <div class="kpi-card teal"><div class="kpi-label">Converted Customers</div><div class="kpi-value" id="kS4">0</div><div class="kpi-sub" id="kS4Sub">Overall conv: 0.0%</div></div>
    <div class="kpi-card coral"><div class="kpi-label">Close Rate (Qual→Won)</div><div class="kpi-value" id="kClose">0.0%</div><div class="kpi-sub" id="kCloseSub">Avg pitch: 0s</div></div>
    <div class="kpi-card"><div class="kpi-label">Avg Calls / Prospect</div><div class="kpi-value" id="kCalls">0.0</div><div class="kpi-sub" id="kCallsSub">6+ call conv: 0%</div></div>
  </section>

  <!-- TAB 1: FUNNEL OVERVIEW -->
  <section class="tab-panel active" id="tab-overview">
    <div class="grid-equal">
      <div class="card">
        <div class="card-header"><div><div class="card-title">4-Stage Marketing &amp; Sales Funnel</div><div class="card-sub">Outreach → Engaged (≥2m) → Qualified (≥5m/Warm) → Converted</div></div><span class="pill pill-teal">Conversion</span></div>
        <div class="chart-box"><canvas id="cFunnel"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header"><div><div class="card-title">Stage-to-Stage Drop-Off Rate (%)</div><div class="card-sub">Biggest friction occurs at Qualification (54.3%) and Close (64.7%)</div></div><span class="pill pill-coral">Drop-Off</span></div>
        <div class="chart-box"><canvas id="cDropoff"></canvas></div>
      </div>
    </div>
    <div class="grid-equal">
      <div class="card">
        <div class="card-header"><div><div class="card-title">Conversion Rate by Channel</div><div class="card-sub">Cellular converts 2.8× better than Telephone (14.74% vs. 5.23%)</div></div></div>
        <div class="chart-box"><canvas id="cChannel"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header"><div><div class="card-title">Retargeting Lift by Prior Campaign Outcome</div><div class="card-sub">Prior winners convert at 65.1% — 7.4× cold prospects (8.8%)</div></div></div>
        <div class="chart-box"><canvas id="cPoutcome"></canvas></div>
      </div>
    </div>
  </section>

  <!-- TAB 2: CHANNELS & TIMING -->
  <section class="tab-panel" id="tab-channels">
    <div class="card" style="margin-bottom:16px;">
      <div class="card-header"><div><div class="card-title">Monthly Outreach Volume vs. Conversion Rate (%)</div><div class="card-sub">May receives 33.4% of outreach at 6.4% conversion, while Mar/Sep/Oct/Dec hit 44–51%</div></div><span class="pill pill-coral">Timing Mismatch</span></div>
      <div class="chart-box"><canvas id="cMonthly"></canvas></div>
    </div>
    <div class="card">
      <div class="card-header"><div><div class="card-title">Monthly Funnel Scorecard</div><div class="card-sub">Compare outreach share vs conversion efficiency across all 10 active campaign months</div></div></div>
      <div class="table-wrap">
        <table id="tMonths">
          <thead><tr><th>Month</th><th class="num">Outreach</th><th class="num">Engaged</th><th class="num">Qualified</th><th class="num">Converted</th><th class="num">Engage %</th><th class="num">Overall Conv %</th></tr></thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: TOUCHPOINTS & SEGMENTS -->
  <section class="tab-panel" id="tab-segments">
    <div class="grid-equal">
      <div class="card">
        <div class="card-header"><div><div class="card-title">Touchpoint Fatigue: Conversion by Call Count</div><div class="card-sub">Conversion drops from 13.0% (1 call) to 5.5% (6+ calls)</div></div><span class="pill pill-amber">3-Call Cap</span></div>
        <div class="chart-box"><canvas id="cTouch"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header"><div><div class="card-title">Conversion Rate by Audience Segment (Job)</div><div class="card-sub">Students (31.4%) &amp; Retired (25.3%) lead conversion</div></div></div>
        <div class="chart-box"><canvas id="cJobs"></canvas></div>
      </div>
    </div>
  </section>

  <!-- TAB 4: SIMULATOR -->
  <section class="tab-panel" id="tab-simulator">
    <div class="callout-note">
      <strong>Funnel Optimization Simulator:</strong> Model the conversion lift from shifting a share of <strong>Telephone</strong> outreach to <strong>Cellular</strong> (14.74% vs. 5.23%) and reallocating low-converting <strong>May</strong> volume (6.44%) to high-efficiency spring/fall windows (~25% conservative target). <em>Illustrative sensitivity model.</em>
    </div>
    <div class="sim-controls">
      <div><div class="slider-label"><span>Shift Telephone Outreach → Cellular</span><span class="slider-val" id="simTelVal">30%</span></div><input type="range" id="simTel" min="0" max="80" step="5" value="30" /></div>
      <div><div class="slider-label"><span>Reallocate May Volume → Peak Windows</span><span class="slider-val" id="simMayVal">20%</span></div><input type="range" id="simMay" min="0" max="60" step="5" value="20" /></div>
    </div>
    <div class="sim-kpi-row">
      <div class="kpi-card"><div class="kpi-label">Baseline Conversions</div><div class="kpi-value" id="sBase">0</div><div class="kpi-sub" id="sBasePct">0.0% conv rate</div></div>
      <div class="kpi-card teal"><div class="kpi-label">Simulated Conversions</div><div class="kpi-value" id="sNew">0</div><div class="kpi-sub" id="sNewPct">0.0% conv rate</div></div>
      <div class="kpi-card blue"><div class="kpi-label">Incremental Conversions</div><div class="kpi-value" id="sGain">+0</div><div class="kpi-sub" id="sGainPct">+0.0% lift</div></div>
      <div class="kpi-card amber"><div class="kpi-label">Calls Freed (3-Call Cap)</div><div class="kpi-value" id="sFreed">0</div><div class="kpi-sub">Excess calls above 3/lead</div></div>
    </div>
    <div class="card"><div class="card-header"><div><div class="card-title">Baseline vs. Optimized Funnel Conversions</div></div></div><div class="chart-box"><canvas id="cSim"></canvas></div></div>
  </section>

  <!-- TAB 5: PLAYBOOK -->
  <section class="tab-panel" id="tab-playbook">
    <div class="grid-equal">
      <div class="insight-card teal">
        <h3>R1 · Reallocate Budget Out of May Into Peak Windows (Mar/Sep/Oct/Dec)</h3>
        <p>May consumes <strong>33.4% of outreach</strong> at just <strong>6.44% conversion</strong>. Shifting 20% of May volume to high-intent spring/fall windows adds <strong>~511 conversions</strong> without extra headcount.</p>
        <div class="rec-meta"><span class="pill pill-teal">+511 est. conversions</span><span class="pill pill-slate">0–30 Days</span></div>
      </div>
      <div class="insight-card">
        <h3>R2 · Prioritize Cellular Over Landline Telephone (2.8× Lift)</h3>
        <p>Cellular converts at <strong>14.74%</strong> vs. <strong>5.23%</strong> on Telephone. Shifting 30% of Telephone outreach to Cellular adds <strong>~429 incremental conversions</strong>.</p>
        <div class="rec-meta"><span class="pill pill-teal">+429 est. conversions</span><span class="pill pill-slate">0–30 Days</span></div>
      </div>
      <div class="insight-card amber">
        <h3>R3 · Enforce a Strict 3-Touchpoint Cap</h3>
        <p>Calls 4+ yield steep diminishing returns (5.49% at 6+ calls). Capping at 3 calls frees <strong>28,043 wasted calls</strong> to re-invest in fresh leads and warm retargeting.</p>
        <div class="rec-meta"><span class="pill pill-amber">28,043 calls reallocated</span><span class="pill pill-slate">Immediate</span></div>
      </div>
      <div class="insight-card coral">
        <h3>R4 · Build a Dedicated Warm-Lead Retargeting &amp; 2-Min Hook</h3>
        <p>Prior campaign winners convert at <strong>65.1%</strong>. Route warm leads to top closers and redesign the first 90 seconds of the script to lift prospects past the 2-minute engagement gate.</p>
        <div class="rec-meta"><span class="pill pill-coral">65.1% warm close rate</span><span class="pill pill-slate">30–60 Days</span></div>
      </div>
    </div>
  </section>
</main>

<footer class="footer"><strong>FUTURE_DS_03 · Marketing Funnel &amp; Conversion Performance Analysis</strong> — Future Interns (Data Science &amp; Analytics Track) · UCI Bank Marketing (n = 41,176).</footer>

<script>
const RAW = {data_json};
const charts = {{}};
function initFilters() {{
  const fill = (id, arr) => {{
    const el = document.getElementById(id);
    arr.forEach((v, i) => {{ const o=document.createElement('option'); o.value=i; o.textContent=v.toUpperCase? v.charAt(0).toUpperCase()+v.slice(1) : v; el.appendChild(o); }});
    el.addEventListener('change', renderAll);
  }};
  fill('fChannel', RAW.channels); fill('fMonth', RAW.months); fill('fPoutcome', RAW.poutcomes); fill('fJob', RAW.jobs);
  document.getElementById('btnReset').addEventListener('click', () => {{ ['fChannel','fMonth','fPoutcome','fJob'].forEach(id=>document.getElementById(id).value='ALL'); renderAll(); }});
}}
document.querySelectorAll('.tab-btn').forEach(btn => btn.addEventListener('click', () => {{
  document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(p=>p.classList.remove('active'));
  btn.classList.add('active'); document.getElementById('tab-'+btn.dataset.tab).classList.add('active');
  Object.values(charts).forEach(ch => ch && ch.resize());
}}));
function makeOrUpdate(k, id, cfg) {{ if (charts[k]) charts[k].destroy(); charts[k] = new Chart(document.getElementById(id).getContext('2d'), cfg); }}
Chart.defaults.font.family = "'Inter', sans-serif"; Chart.defaults.color = '#64748B';
let curCells = [];

function getCells() {{
  const fc=document.getElementById('fChannel').value, fm=document.getElementById('fMonth').value, fp=document.getElementById('fPoutcome').value, fj=document.getElementById('fJob').value;
  return RAW.cells.filter(c => (fc==='ALL'||c[0]==fc)&&(fm==='ALL'||c[1]==fm)&&(fp==='ALL'||c[2]==fp)&&(fj==='ALL'||c[4]==fj));
}}

function renderAll() {{
  const cells = getCells(); curCells = cells;
  let n=0, eng=0, qual=0, conv=0, calls=0, dur=0;
  let excessCalls = 0, c6n=0, c6conv=0;
  for (const c of cells) {{
    n+=c[5]; eng+=c[6]; qual+=c[7]; conv+=c[8]; calls+=c[9]; dur+=c[10];
    if (c[3]>=3) excessCalls += Math.max(0, c[9] - c[5]*3);
    if (c[3]===4) {{ c6n+=c[5]; c6conv+=c[8]; }}
  }}
  document.getElementById('sliceSummary').innerHTML = `Showing <strong>${{n.toLocaleString()}}</strong> of 41,176 prospects.`;
  document.getElementById('kS1').textContent = n.toLocaleString();
  document.getElementById('kS1Sub').textContent = `Total calls: ${{calls.toLocaleString()}}`;
  document.getElementById('kS2').textContent = eng.toLocaleString();
  document.getElementById('kS2Sub').textContent = `Rate: ${{(n?eng/n*100:0).toFixed(1)}}%`;
  document.getElementById('kS3').textContent = qual.toLocaleString();
  document.getElementById('kS3Sub').textContent = `Of engaged: ${{(eng?qual/eng*100:0).toFixed(1)}}%`;
  document.getElementById('kS4').textContent = conv.toLocaleString();
  document.getElementById('kS4Sub').textContent = `Overall conv: ${{(n?conv/n*100:0).toFixed(2)}}%`;
  document.getElementById('kClose').textContent = (qual?conv/qual*100:0).toFixed(1) + '%';
  document.getElementById('kCloseSub').textContent = `Avg pitch: ${{(n?dur/n:0).toFixed(0)}}s`;
  document.getElementById('kCalls').textContent = (n?calls/n:0).toFixed(2);
  document.getElementById('kCallsSub').textContent = `6+ call conv: ${{(c6n?c6conv/c6n*100:0).toFixed(1)}}%`;

  // Funnel & Dropoff
  makeOrUpdate('funnel', 'cFunnel', {{
    type:'bar', data:{{ labels:['1. Outreach','2. Engaged (≥2m)','3. Qualified (≥5m)','4. Converted'], datasets:[{{ data:[n,eng,qual,conv], backgroundColor:['#1E3A5F','#2563EB','#3B82F6','#0D9488'], borderRadius:5 }}] }},
    options:{{ indexAxis:'y', responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{color:'#F1F5F9'}}}}, y:{{grid:{{display:false}}}} }} }}
  }});
  const d1 = n?(n-eng)/n*100:0, d2 = eng?(eng-qual)/eng*100:0, d3 = qual?(qual-conv)/qual*100:0;
  makeOrUpdate('dropoff', 'cDropoff', {{
    type:'bar', data:{{ labels:['Outreach → Engaged','Engaged → Qualified','Qualified → Converted'], datasets:[{{ data:[+d1.toFixed(1),+d2.toFixed(1),+d3.toFixed(1)], backgroundColor:['#D97706','#DC2626','#DC2626'], borderRadius:5 }}] }},
    options:{{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  // Agg helpers
  const agg = (idx, names) => {{
    const m = names.map(name => ({{ name, n:0, eng:0, qual:0, conv:0 }}));
    cells.forEach(c => {{ const x=m[c[idx]]; x.n+=c[5]; x.eng+=c[6]; x.qual+=c[7]; x.conv+=c[8]; }});
    return m.map(x => ({{ ...x, rate: x.n? +(x.conv/x.n*100).toFixed(2) : 0 }}));
  }};

  const chD = agg(0, RAW.channels);
  makeOrUpdate('channel', 'cChannel', {{
    type:'bar', data:{{ labels: chD.map(x=>x.name.toUpperCase()), datasets:[{{ data:chD.map(x=>x.rate), backgroundColor:['#0D9488','#DC2626'], borderRadius:5 }}] }},
    options:{{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  const poD = agg(2, RAW.poutcomes);
  makeOrUpdate('poutcome', 'cPoutcome', {{
    type:'bar', data:{{ labels: poD.map(x=>x.name.toUpperCase()), datasets:[{{ data:poD.map(x=>x.rate), backgroundColor:['#64748B','#2563EB','#0D9488'], borderRadius:5 }}] }},
    options:{{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  // Monthly
  const moD = agg(1, RAW.months);
  makeOrUpdate('monthly', 'cMonthly', {{
    type:'bar',
    data:{{
      labels: moD.map(x=>x.name.toUpperCase()),
      datasets:[
        {{ label:'Outreach Volume', data:moD.map(x=>x.n), backgroundColor: moD.map(x=>x.name==='may'?'#DC2626':x.rate>=40?'#0D9488':'#1E3A5F'), borderRadius:4, yAxisID:'y' }},
        {{ label:'Conversion Rate %', data:moD.map(x=>x.rate), type:'line', borderColor:'#D97706', backgroundColor:'#D97706', tension:0.2, borderWidth:2.5, pointRadius:4, yAxisID:'y1' }}
      ]
    }},
    options:{{ responsive:true, maintainAspectRatio:false, scales:{{ x:{{grid:{{display:false}}}}, y:{{position:'left', grid:{{color:'#F1F5F9'}}}}, y1:{{position:'right', grid:{{display:false}}, ticks:{{callback:v=>v+'%'}}}} }} }}
  }});

  document.querySelector('#tMonths tbody').innerHTML = moD.map(x => `
    <tr><td><strong>${{x.name.toUpperCase()}}</strong></td><td class="num">${{x.n.toLocaleString()}}</td><td class="num">${{x.eng.toLocaleString()}}</td><td class="num">${{x.qual.toLocaleString()}}</td><td class="num">${{x.conv.toLocaleString()}}</td><td class="num">${{(x.n?x.eng/x.n*100:0).toFixed(1)}}%</td><td class="num ${{x.rate>=25?'pos':x.rate<8?'neg':''}}">${{x.rate.toFixed(2)}}%</td></tr>`).join('');

  // Touchpoints & Jobs
  const tD = agg(3, RAW.touches);
  makeOrUpdate('touch', 'cTouch', {{
    type:'bar', data:{{ labels:tD.map(x=>x.name), datasets:[{{ data:tD.map(x=>x.rate), backgroundColor:['#0D9488','#2563EB','#2563EB','#D97706','#DC2626'], borderRadius:5 }}] }},
    options:{{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}} }} }}
  }});

  const jD = agg(4, RAW.jobs).sort((a,b)=>b.rate-a.rate);
  makeOrUpdate('jobs', 'cJobs', {{
    type:'bar', data:{{ labels:jD.map(x=>x.name), datasets:[{{ data:jD.map(x=>x.rate), backgroundColor:jD.map(x=>x.rate>=15?'#0D9488':x.rate>=11?'#2563EB':'#64748B'), borderRadius:4 }}] }},
    options:{{ indexAxis:'y', responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{ticks:{{callback:v=>v+'%'}}, grid:{{color:'#F1F5F9'}}}}, y:{{grid:{{display:false}}, ticks:{{font:{{size:11}}}}}} }} }}
  }});

  renderSim(n, conv, excessCalls, chD, moD);
}}

function renderSim(n, conv, excessCalls, chD, moD) {{
  const sTel = +document.getElementById('simTel').value / 100.0;
  const sMay = +document.getElementById('simMay').value / 100.0;
  document.getElementById('simTelVal').textContent = Math.round(sTel*100) + '%';
  document.getElementById('simMayVal').textContent = Math.round(sMay*100) + '%';

  const telObj = chD.find(x=>x.name==='telephone') || {{n:0, rate:0}};
  const cellObj = chD.find(x=>x.name==='cellular') || {{n:0, rate:14.74}};
  const telGain = Math.max(0, Math.round(telObj.n * sTel * Math.max(0, (cellObj.rate - telObj.rate)/100)));

  const mayObj = moD.find(x=>x.name==='may') || {{n:0, rate:6.44}};
  const mayGain = Math.max(0, Math.round(mayObj.n * sMay * Math.max(0, 0.25 - mayObj.rate/100)));

  const newConv = conv + telGain + mayGain;
  const gain = telGain + mayGain;
  document.getElementById('sBase').textContent = conv.toLocaleString();
  document.getElementById('sBasePct').textContent = `${{(n?conv/n*100:0).toFixed(2)}}% conv rate`;
  document.getElementById('sNew').textContent = newConv.toLocaleString();
  document.getElementById('sNewPct').textContent = `${{(n?newConv/n*100:0).toFixed(2)}}% conv rate`;
  document.getElementById('sGain').textContent = '+' + gain.toLocaleString();
  document.getElementById('sGainPct').textContent = `+${{(conv?gain/conv*100:0).toFixed(1)}}% lift`;
  document.getElementById('sFreed').textContent = excessCalls.toLocaleString();

  makeOrUpdate('sim', 'cSim', {{
    type:'bar',
    data:{{ labels:['Baseline Conversions','+Channel Shift (Tel→Cell)','+Timing Shift (May→Peak)','Combined Optimized'], datasets:[{{ data:[conv, conv+telGain, conv+mayGain, newConv], backgroundColor:['#64748B','#2563EB','#D97706','#0D9488'], borderRadius:6 }}] }},
    options:{{ responsive:true, maintainAspectRatio:false, plugins:{{legend:{{display:false}}}}, scales:{{ x:{{grid:{{display:false}}}}, y:{{grid:{{color:'#F1F5F9'}}}} }} }}
  }});
}}

document.getElementById('simTel').addEventListener('input', renderAll);
document.getElementById('simMay').addEventListener('input', renderAll);
initFilters();
renderAll();
</script>
</body>
</html>
"""

    out = DASH_DIR / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Dashboard generated: {out} ({out.stat().st_size / 1024:.1f} KB, {len(cells)} aggregated cells)")


if __name__ == "__main__":
    main()
