"""
╔══════════════════════════════════════════════════════════════════════╗
║        DevPulse — Software Developer Performance Analysis            ║
║        100% Standard Library · Zero pip installs required            ║
╠══════════════════════════════════════════════════════════════════════╣
║  HOW TO RUN:                                                         ║
║    python devpulse.py                                                ║
║    Open → http://localhost:8080                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import json
import math
import random
import sys
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

# ══════════════════════════════════════════════════════════════════════
#  DATA GENERATION
# ══════════════════════════════════════════════════════════════════════

TEAMS       = ["Backend", "Frontend", "DevOps", "QA", "Mobile", "Data"]
SENIORITIES = ["Junior", "Mid", "Senior", "Lead", "Principal"]
SPRINTS     = [f"S{i}" for i in range(1, 17)]   # 16 sprints

FIRST_NAMES = [
    "Arun","Priya","Karthik","Divya","Ravi","Sneha","Vikram","Ananya",
    "Suresh","Meena","Arjun","Lakshmi","Dev","Nisha","Rohan","Kavya",
    "Amit","Pooja","Siddharth","Deepa","Rahul","Swathi","Ajay","Rekha",
    "Nikhil","Shreya","Ganesh","Vani","Harish","Bhavya","Mani","Lavanya",
    "Prasad","Keerthi","Senthil","Devi","Rajesh","Geetha","Manoj","Suma",
]
LAST_NAMES = [
    "Kumar","Sharma","Patel","Singh","Reddy","Nair","Rao","Gupta",
    "Verma","Iyer","Pillai","Menon","Joshi","Chatterjee","Das","Bose",
]

LANGUAGES  = ["Python","JavaScript","TypeScript","Java","Go","Rust","C++","SQL","Kotlin","Swift"]
FRAMEWORKS = ["React","Django","Spring","FastAPI","Vue","Angular","Flutter","Rails","Next.js","Express"]
TOOLS      = ["Docker","Kubernetes","AWS","Git","CI/CD","Terraform","Redis","PostgreSQL","Kafka","GraphQL"]

def seeded_rand(seed_val):
    r = random.Random(seed_val)
    return r

def trend_series(rng, base, length=16, variance=0.2, growth=0.0):
    """Realistic trending series with noise + optional drift."""
    vals, cur = [], float(base)
    for i in range(length):
        noise = rng.gauss(0, base * variance)
        drift = growth * i
        cur   = max(0.0, cur + noise + drift / length)
        vals.append(round(cur, 1))
    return vals

def score_color(score):
    if score >= 80: return "green"
    if score >= 60: return "yellow"
    if score >= 40: return "orange"
    return "red"

def generate_developer(dev_id: int) -> dict:
    rng   = seeded_rand(dev_id * 137 + 7)
    first = FIRST_NAMES[dev_id % len(FIRST_NAMES)]
    last  = LAST_NAMES[dev_id  % len(LAST_NAMES)]
    team  = TEAMS[dev_id % len(TEAMS)]
    level = SENIORITIES[dev_id % len(SENIORITIES)]

    base_commit = {"Junior":20,"Mid":40,"Senior":65,"Lead":55,"Principal":45}[level]
    base_pr     = {"Junior":6, "Mid":14,"Senior":22,"Lead":18,"Principal":14}[level]
    base_review = {"Junior":3, "Mid":8, "Senior":16,"Lead":22,"Principal":28}[level]

    commits_t   = trend_series(rng, base_commit,  variance=0.25)
    prs_t       = trend_series(rng, base_pr,      variance=0.2)
    bugs_t      = trend_series(rng, max(1, base_commit*0.12), variance=0.35)
    review_t    = trend_series(rng, base_review,  variance=0.2)
    velocity_t  = trend_series(rng, base_commit*0.85, variance=0.2)
    coverage_t  = trend_series(rng, rng.uniform(60,95), variance=0.05, growth=rng.uniform(-2,4))
    review_score_t = trend_series(rng, rng.uniform(55,95), variance=0.08)
    mttr_t      = trend_series(rng, rng.uniform(1,8), variance=0.3)
    deploy_t    = trend_series(rng, rng.uniform(2,14), variance=0.2)

    avg_c  = round(sum(commits_t)/len(commits_t), 1)
    avg_p  = round(sum(prs_t)/len(prs_t), 1)
    avg_b  = round(sum(bugs_t)/len(bugs_t), 1)
    avg_rs = round(sum(review_score_t)/len(review_score_t), 1)
    avg_cv = round(sum(coverage_t)/len(coverage_t), 1)
    avg_dp = round(sum(deploy_t)/len(deploy_t), 1)
    avg_mt = round(sum(mttr_t)/len(mttr_t), 1)

    perf = min(100, max(0, round(
        avg_c  * 0.30 +
        avg_p  * 2.2  +
        avg_rs * 0.25 -
        avg_b  * 2.5  +
        avg_cv * 0.15 +
        avg_dp * 0.8  +
        rng.uniform(-5, 5), 1
    )))

    last_delta = commits_t[-1] - commits_t[-3]
    trend = "up" if last_delta > 2 else ("down" if last_delta < -2 else "flat")

    skills = {}
    skill_pool = LANGUAGES + FRAMEWORKS + TOOLS
    chosen = rng.sample(skill_pool, k=8)
    for s in chosen:
        skills[s] = rng.randint(45, 100)

    joined = (datetime.now() - timedelta(days=rng.randint(60, 2500))).strftime("%Y-%m-%d")
    yoe    = round((datetime.now() - datetime.strptime(joined, "%Y-%m-%d")).days / 365.0, 1)

    monthly_commits = []
    for mo in ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]:
        monthly_commits.append({"month": mo, "commits": rng.randint(int(avg_c*0.5), int(avg_c*2.0))})

    pr_merge_rate  = round(rng.uniform(72, 99), 1)
    code_review_given  = rng.randint(10, 80)
    incidents_caused   = rng.randint(0, 5)
    doc_contributions  = rng.randint(0, 30)

    return {
        "id"          : dev_id,
        "name"        : f"{first} {last}",
        "avatar"      : first[0].upper(),
        "team"        : team,
        "seniority"   : level,
        "email"       : f"{first.lower()}.{last.lower()}@devpulse.io",
        "joined"      : joined,
        "yoe"         : yoe,
        "performance_score": perf,
        "score_tier"  : score_color(perf),
        "trend"       : trend,
        "sprints"     : SPRINTS,
        "commits_t"   : commits_t,
        "prs_t"       : prs_t,
        "bugs_t"      : bugs_t,
        "review_t"    : review_t,
        "velocity_t"  : velocity_t,
        "coverage_t"  : coverage_t,
        "review_score_t": review_score_t,
        "mttr_t"      : mttr_t,
        "deploy_t"    : deploy_t,
        "monthly_commits": monthly_commits,
        "metrics": {
            "avg_commits"     : avg_c,
            "avg_prs"         : avg_p,
            "avg_bugs"        : avg_b,
            "avg_review_score": avg_rs,
            "code_coverage"   : avg_cv,
            "deploy_freq"     : avg_dp,
            "mttr_hours"      : avg_mt,
            "pr_merge_rate"   : pr_merge_rate,
            "code_review_given": code_review_given,
            "incidents_caused": incidents_caused,
            "doc_contributions": doc_contributions,
        },
        "skills": skills,
    }

print("Generating developer dataset…")
DEVELOPERS = {i: generate_developer(i) for i in range(40)}
print(f"✓ {len(DEVELOPERS)} developers ready.")

# ══════════════════════════════════════════════════════════════════════
#  ANALYTICS
# ══════════════════════════════════════════════════════════════════════

def kpi_overview():
    devs    = list(DEVELOPERS.values())
    scores  = [d["performance_score"]       for d in devs]
    commits = [d["metrics"]["avg_commits"]  for d in devs]
    bugs    = [d["metrics"]["avg_bugs"]     for d in devs]
    cov     = [d["metrics"]["code_coverage"]for d in devs]
    prs     = [d["metrics"]["avg_prs"]      for d in devs]
    dp      = [d["metrics"]["deploy_freq"]  for d in devs]

    top3 = sorted(devs, key=lambda d: d["performance_score"], reverse=True)[:3]
    at_risk = [d for d in devs if d["performance_score"] < 40]
    tiers   = {"Excellent":0,"Good":0,"Low":0,"At Risk":0}
    for d in devs:
        s = d["performance_score"]
        if s >= 80: tiers["Excellent"] += 1
        elif s >= 60: tiers["Good"] += 1
        elif s >= 40: tiers["Low"] += 1
        else: tiers["At Risk"] += 1

    return {
        "total_developers": len(devs),
        "avg_performance" : round(sum(scores)  / len(scores),  1),
        "avg_commits"     : round(sum(commits)  / len(commits), 1),
        "avg_bugs"        : round(sum(bugs)     / len(bugs),    1),
        "avg_coverage"    : round(sum(cov)      / len(cov),     1),
        "avg_prs"         : round(sum(prs)      / len(prs),     1),
        "avg_deploy_freq" : round(sum(dp)       / len(dp),      1),
        "top_performers"  : [{"name":d["name"],"score":d["performance_score"],
                              "team":d["team"],"avatar":d["avatar"]} for d in top3],
        "at_risk"         : [{"name":d["name"],"score":d["performance_score"],
                              "team":d["team"],"avatar":d["avatar"]} for d in at_risk],
        "tiers"           : tiers,
    }

def team_summary():
    summary = {}
    for d in DEVELOPERS.values():
        t = d["team"]
        if t not in summary:
            summary[t] = {"team":t,"count":0,"scores":[],"commits":[],"bugs":[],
                          "prs":[],"coverage":[],"deploy":[]}
        m = d["metrics"]
        summary[t]["count"]    += 1
        summary[t]["scores"].append(d["performance_score"])
        summary[t]["commits"].append(m["avg_commits"])
        summary[t]["bugs"].append(m["avg_bugs"])
        summary[t]["prs"].append(m["avg_prs"])
        summary[t]["coverage"].append(m["code_coverage"])
        summary[t]["deploy"].append(m["deploy_freq"])

    result = []
    for t, v in summary.items():
        n = v["count"]
        result.append({
            "team"      : t,
            "headcount" : n,
            "avg_score" : round(sum(v["scores"])  / n, 1),
            "avg_commits": round(sum(v["commits"]) / n, 1),
            "avg_bugs"  : round(sum(v["bugs"])     / n, 1),
            "avg_prs"   : round(sum(v["prs"])      / n, 1),
            "avg_coverage": round(sum(v["coverage"])/ n, 1),
            "avg_deploy": round(sum(v["deploy"])   / n, 1),
        })
    return sorted(result, key=lambda x: x["avg_score"], reverse=True)

def leaderboard():
    devs = sorted(DEVELOPERS.values(), key=lambda d: d["performance_score"], reverse=True)
    return [{"rank":i+1,"id":d["id"],"name":d["name"],"team":d["team"],
             "score":d["performance_score"],"trend":d["trend"],"avatar":d["avatar"],
             "seniority":d["seniority"]} for i,d in enumerate(devs)]

# ══════════════════════════════════════════════════════════════════════
#  HTML (inline)
# ══════════════════════════════════════════════════════════════════════

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>DevPulse · Analytics</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Outfit:wght@300;400;600;700;900&display=swap" rel="stylesheet"/>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.2/dist/chart.umd.min.js"></script>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#070b14;--surface:#0d1220;--s2:#141927;--s3:#1b2133;
  --border:#1e2740;--border2:#252e45;
  --accent:#3dffc0;--a2:#6c63ff;--a3:#ff5f7e;--a4:#ffd166;--a5:#4fc3f7;
  --text:#dde3f0;--muted:#5a6580;--font:'Outfit',sans-serif;--mono:'DM Mono',monospace;
  --r:10px;
}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--text);font-family:var(--font);min-height:100vh;overflow-x:hidden}
::-webkit-scrollbar{width:5px;height:5px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:var(--border2);border-radius:4px}

/* ── LAYOUT ─────────────────────────────────────────────────────── */
.shell{display:flex;min-height:100vh}
.sidebar{width:220px;background:var(--surface);border-right:1px solid var(--border);
         display:flex;flex-direction:column;padding:0 0 2rem;
         position:fixed;top:0;left:0;bottom:0;z-index:30;overflow-y:auto}
.main{margin-left:220px;padding:1.75rem 2rem;flex:1;min-width:0}
@media(max-width:800px){.sidebar{display:none}.main{margin-left:0;padding:1rem}}

/* ── SIDEBAR ──────────────────────────────────────────────────── */
.logo{padding:1.4rem 1.2rem 1rem;font-size:1.25rem;font-weight:900;
      color:var(--accent);letter-spacing:-.03em;border-bottom:1px solid var(--border)}
.logo sub{font-size:.58rem;color:var(--muted);font-weight:400;display:block;
          letter-spacing:.12em;text-transform:uppercase;margin-top:.15rem}
.nav-section{font-size:.58rem;text-transform:uppercase;letter-spacing:.14em;
             color:var(--muted);padding:.9rem 1.2rem .35rem;font-family:var(--mono)}
.nav-item{display:flex;align-items:center;gap:.7rem;width:100%;padding:.6rem 1.2rem;
          border:none;background:none;cursor:pointer;font-family:var(--font);font-size:.82rem;
          font-weight:600;color:var(--muted);transition:all .18s;text-align:left;
          border-left:3px solid transparent}
.nav-item:hover{color:var(--text);background:var(--s2)}
.nav-item.active{color:var(--accent);background:rgba(61,255,192,.06);border-left-color:var(--accent)}
.nav-icon{font-size:1rem;width:20px;text-align:center;flex-shrink:0}

/* ── PAGE HEADER ─────────────────────────────────────────────── */
.ph{display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:1.5rem;gap:1rem;flex-wrap:wrap}
.ph-title{font-size:1.5rem;font-weight:900;letter-spacing:-.04em}
.ph-title em{color:var(--accent);font-style:normal}
.ph-sub{font-size:.72rem;color:var(--muted);font-family:var(--mono);margin-top:.2rem}
.page{display:none}.page.active{display:block;animation:fi .28s ease}
@keyframes fi{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}

/* ── KPI STRIP ───────────────────────────────────────────────── */
.kpi-strip{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:.9rem;margin-bottom:1.5rem}
.kpi{background:var(--surface);border:1px solid var(--border);border-radius:var(--r);
     padding:1.1rem 1.1rem .9rem;position:relative;overflow:hidden;transition:transform .2s,border-color .2s}
.kpi:hover{transform:translateY(-2px);border-color:var(--border2)}
.kpi::after{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:var(--accent)}
.kpi.p::after{background:var(--a2)}.kpi.y::after{background:var(--a4)}.kpi.r::after{background:var(--a3)}.kpi.b::after{background:var(--a5)}
.kpi-l{font-size:.6rem;font-family:var(--mono);color:var(--muted);text-transform:uppercase;letter-spacing:.1em;margin-bottom:.45rem}
.kpi-v{font-size:1.9rem;font-weight:900;letter-spacing:-.05em;line-height:1}
.kpi-d{font-size:.7rem;color:var(--muted);margin-top:.3rem}

/* ── GRID ────────────────────────────────────────────────────── */
.g2{display:grid;grid-template-columns:1fr 1fr;gap:1.2rem}
.g3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:1.2rem}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:1.2rem}
@media(max-width:1100px){.g4{grid-template-columns:1fr 1fr}.g3{grid-template-columns:1fr 1fr}}
@media(max-width:700px){.g2,.g3,.g4{grid-template-columns:1fr}}

/* ── CARD ────────────────────────────────────────────────────── */
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--r);padding:1.25rem}
.card+.card{margin-top:0}
.ct{font-size:.65rem;font-family:var(--mono);text-transform:uppercase;letter-spacing:.1em;
    color:var(--muted);margin-bottom:1rem;display:flex;align-items:center;gap:.5rem}
.ct::before{content:'';width:6px;height:6px;border-radius:50%;background:var(--accent);flex-shrink:0}
.ct.r::before{background:var(--a3)}.ct.y::before{background:var(--a4)}.ct.p::before{background:var(--a2)}

/* ── TABLE ───────────────────────────────────────────────────── */
.tbl-wrap{overflow-x:auto}
.tbl{width:100%;border-collapse:collapse;font-size:.82rem}
.tbl th{font-family:var(--mono);font-size:.62rem;color:var(--muted);text-transform:uppercase;
        letter-spacing:.07em;padding:.55rem .8rem;text-align:left;border-bottom:1px solid var(--border);
        white-space:nowrap}
.tbl td{padding:.7rem .8rem;border-bottom:1px solid rgba(255,255,255,.025);vertical-align:middle}
.tbl tr:hover td{background:var(--s2)}
.tbl tr:last-child td{border:none}

/* ── BADGE ───────────────────────────────────────────────────── */
.badge{display:inline-block;padding:.18rem .5rem;border-radius:4px;font-size:.65rem;
       font-family:var(--mono);font-weight:500;text-transform:uppercase;white-space:nowrap}
.bg{background:rgba(61,255,192,.1);color:var(--accent)}
.bp{background:rgba(108,99,255,.15);color:var(--a2)}
.br{background:rgba(255,95,126,.12);color:var(--a3)}
.by{background:rgba(255,209,102,.12);color:var(--a4)}
.bb{background:rgba(79,195,247,.12);color:var(--a5)}
.bx{background:rgba(90,101,128,.12);color:var(--muted)}

/* ── SCORE BAR ───────────────────────────────────────────────── */
.sb-wrap{display:flex;align-items:center;gap:.6rem;min-width:110px}
.sb{flex:1;height:5px;background:var(--border);border-radius:3px;overflow:hidden}
.sb-f{height:100%;border-radius:3px;background:linear-gradient(90deg,var(--a2),var(--accent));
      transition:width .7s cubic-bezier(.4,0,.2,1)}
.sb-n{font-family:var(--mono);font-size:.72rem;min-width:28px;text-align:right;color:var(--text)}

/* ── AVATAR ──────────────────────────────────────────────────── */
.av{width:32px;height:32px;border-radius:50%;background:linear-gradient(135deg,var(--a2),var(--accent));
    display:inline-flex;align-items:center;justify-content:center;
    font-weight:900;font-size:.8rem;color:#000;flex-shrink:0}
.av.lg{width:48px;height:48px;font-size:1.1rem}

/* ── TREND ───────────────────────────────────────────────────── */
.up{color:var(--accent)}.down{color:var(--a3)}.flat{color:var(--muted)}

/* ── TOOLBAR ─────────────────────────────────────────────────── */
.toolbar{display:flex;gap:.75rem;flex-wrap:wrap;margin-bottom:1.25rem;align-items:center}
.inp{background:var(--s2);border:1px solid var(--border);border-radius:8px;
     padding:.55rem .9rem;color:var(--text);font-family:var(--font);font-size:.82rem;outline:none;
     transition:border .2s;min-width:190px;flex:1}
.inp:focus{border-color:var(--accent)}.inp::placeholder{color:var(--muted)}
select.inp{cursor:pointer;flex:unset;min-width:140px}

/* ── BUTTON ──────────────────────────────────────────────────── */
.btn{padding:.5rem 1rem;border-radius:8px;border:none;cursor:pointer;
     font-family:var(--font);font-weight:700;font-size:.78rem;transition:all .18s;white-space:nowrap}
.btn-p{background:var(--accent);color:#000}.btn-p:hover{opacity:.85}
.btn-o{background:transparent;border:1px solid var(--border);color:var(--text)}.btn-o:hover{border-color:var(--accent);color:var(--accent)}

/* ── OVERLAY / MODAL ─────────────────────────────────────────── */
.overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.75);z-index:100;
         align-items:center;justify-content:center;backdrop-filter:blur(6px);padding:1rem}
.overlay.open{display:flex}
.modal{background:var(--surface);border:1px solid var(--border2);border-radius:14px;
       width:min(900px,98vw);max-height:92vh;overflow-y:auto;padding:2rem;
       animation:fi .22s ease}
.mc{float:right;background:none;border:none;color:var(--muted);font-size:1.3rem;cursor:pointer}
.mc:hover{color:var(--a3)}

/* ── LB ROW ──────────────────────────────────────────────────── */
.lb-row{display:flex;align-items:center;gap:.85rem;padding:.7rem .5rem;
        border-radius:8px;transition:background .15s;cursor:pointer}
.lb-row:hover{background:var(--s2)}
.lb-rk{font-family:var(--mono);font-size:.78rem;color:var(--muted);min-width:26px;text-align:center}
.lb-rk.g1{color:var(--a4);font-weight:700}.lb-rk.g2{color:#a8b2be}.lb-rk.g3{color:#b07c3e}
.lb-name{flex:1}.lb-nm{font-size:.86rem;font-weight:600}
.lb-tm{font-size:.7rem;color:var(--muted)}

/* ── COMPARE BAR ─────────────────────────────────────────────── */
.cbar{position:fixed;bottom:0;left:220px;right:0;background:var(--surface);
      border-top:2px solid var(--accent);padding:.9rem 2rem;display:none;
      align-items:center;justify-content:space-between;z-index:40;gap:1rem;flex-wrap:wrap}
.cbar.open{display:flex}
@media(max-width:800px){.cbar{left:0}}

/* ── SPINNER ─────────────────────────────────────────────────── */
.spin{display:inline-block;width:16px;height:16px;border:2px solid var(--border2);
      border-top-color:var(--accent);border-radius:50%;animation:sp .6s linear infinite}
@keyframes sp{to{transform:rotate(360deg)}}
.loading{display:flex;align-items:center;justify-content:center;padding:3rem;
         gap:.75rem;color:var(--muted);font-size:.82rem}

/* ── TEAM CARD ───────────────────────────────────────────────── */
.team-card{background:var(--s2);border:1px solid var(--border);border-radius:var(--r);
           padding:1.15rem;transition:all .2s;cursor:default}
.team-card:hover{border-color:var(--accent);transform:translateY(-2px)}
.tc-name{font-size:.95rem;font-weight:800;margin-bottom:.65rem}

/* ── SKILL PILLS ─────────────────────────────────────────────── */
.skill-pill{display:inline-block;padding:.2rem .55rem;border-radius:5px;font-size:.66rem;
            font-family:var(--mono);background:var(--s3);color:var(--text);margin:.2rem}

/* ── COMPARE CHECK ───────────────────────────────────────────── */
.cck{cursor:pointer;accent-color:var(--accent);width:15px;height:15px}
</style>
</head>
<body>
<div class="shell">

<!-- ── SIDEBAR ───────────────────────────────────────────────── -->
<aside class="sidebar">
  <div class="logo">DevPulse<sub>Performance Analytics</sub></div>
  <div class="nav-section">Main</div>
  <button class="nav-item active" onclick="nav('dashboard')"><span class="nav-icon">⚡</span>Dashboard</button>
  <button class="nav-item" onclick="nav('developers')"><span class="nav-icon">👥</span>Developers</button>
  <button class="nav-item" onclick="nav('leaderboard')"><span class="nav-icon">🏆</span>Leaderboard</button>
  <div class="nav-section">Insights</div>
  <button class="nav-item" onclick="nav('teams')"><span class="nav-icon">🗂</span>Teams</button>
  <button class="nav-item" onclick="nav('trends')"><span class="nav-icon">📈</span>Trends</button>
  <button class="nav-item" onclick="nav('dora')"><span class="nav-icon">🚀</span>DORA Metrics</button>
  <div class="nav-section">Tools</div>
  <button class="nav-item" onclick="nav('compare')"><span class="nav-icon">⚖️</span>Compare</button>
</aside>

<!-- ── MAIN ──────────────────────────────────────────────────── -->
<main class="main">

<!-- ══ DASHBOARD ══════════════════════════════════════════════ -->
<section id="page-dashboard" class="page active">
  <div class="ph">
    <div><div class="ph-title">Overview <em>Dashboard</em></div>
    <div class="ph-sub">/ home / overview · all 40 developers</div></div>
    <button class="btn btn-o" onclick="loadDashboard()">↻ Refresh</button>
  </div>
  <div class="kpi-strip" id="kpi-strip"><div class="loading"><span class="spin"></span>Loading…</div></div>
  <div class="g2" style="margin-bottom:1.2rem">
    <div class="card"><div class="ct">Team Avg Performance Score</div><canvas id="teamBarChart" height="220"></canvas></div>
    <div class="card"><div class="ct">Score Tier Distribution</div><canvas id="tierDoughnut" height="220"></canvas></div>
  </div>
  <div class="g2" style="margin-bottom:1.2rem">
    <div class="card"><div class="ct">Commits vs Bugs (All Devs)</div><canvas id="scatterChart" height="220"></canvas></div>
    <div class="card"><div class="ct">Avg Commits per Sprint — Org</div><canvas id="orgLineChart" height="220"></canvas></div>
  </div>
  <div class="g2">
    <div class="card"><div class="ct">🥇 Top Performers</div><div id="top-list"></div></div>
    <div class="card"><div class="ct r">⚠ At Risk</div><div id="risk-list"></div></div>
  </div>
</section>

<!-- ══ DEVELOPERS ═════════════════════════════════════════════ -->
<section id="page-developers" class="page">
  <div class="ph">
    <div><div class="ph-title">All <em>Developers</em></div>
    <div class="ph-sub">/ developers · 40 total</div></div>
  </div>
  <div class="toolbar">
    <input class="inp" id="dev-search" placeholder="🔍  Search name / team…" oninput="filterDevs()"/>
    <select class="inp" id="tf" onchange="filterDevs()">
      <option value="">All Teams</option>
      <option>Backend</option><option>Frontend</option><option>DevOps</option>
      <option>QA</option><option>Mobile</option><option>Data</option>
    </select>
    <select class="inp" id="lf" onchange="filterDevs()">
      <option value="">All Levels</option>
      <option>Junior</option><option>Mid</option><option>Senior</option>
      <option>Lead</option><option>Principal</option>
    </select>
    <select class="inp" id="sf" onchange="filterDevs()">
      <option value="performance_score">↓ Score</option>
      <option value="avg_commits">↓ Commits</option>
      <option value="avg_bugs">↑ Bugs</option>
      <option value="name">A–Z Name</option>
    </select>
  </div>
  <div class="card" style="padding:0;overflow:hidden">
    <div class="tbl-wrap">
      <table class="tbl">
        <thead><tr>
          <th>✓</th><th>Developer</th><th>Team</th><th>Level</th>
          <th>Score</th><th>Commits</th><th>PRs</th><th>Bugs</th>
          <th>Coverage</th><th>Trend</th><th></th>
        </tr></thead>
        <tbody id="dev-tbody"><tr><td colspan="11" class="loading"><span class="spin"></span>Loading…</td></tr></tbody>
      </table>
    </div>
  </div>
</section>

<!-- ══ LEADERBOARD ════════════════════════════════════════════ -->
<section id="page-leaderboard" class="page">
  <div class="ph">
    <div><div class="ph-title">🏆 <em>Leaderboard</em></div>
    <div class="ph-sub">/ leaderboard · ranked by performance score</div></div>
  </div>
  <div class="g2">
    <div class="card" style="max-height:680px;overflow-y:auto" id="lb-list"></div>
    <div style="display:flex;flex-direction:column;gap:1.2rem">
      <div class="card"><div class="ct">Top 10 — Scores</div><canvas id="lbBarChart" height="280"></canvas></div>
      <div class="card"><div class="ct p">Seniority Distribution</div><canvas id="seniorityPie" height="200"></canvas></div>
    </div>
  </div>
</section>

<!-- ══ TEAMS ══════════════════════════════════════════════════ -->
<section id="page-teams" class="page">
  <div class="ph">
    <div><div class="ph-title">Team <em>Analytics</em></div>
    <div class="ph-sub">/ teams · 6 teams</div></div>
  </div>
  <div class="g3" id="team-cards" style="margin-bottom:1.2rem"></div>
  <div class="g2" style="margin-bottom:1.2rem">
    <div class="card"><div class="ct">Radar — Avg Score / Commits / PRs</div><canvas id="radarChart" height="280"></canvas></div>
    <div class="card"><div class="ct y">Team Bug Rate</div><canvas id="bugBarChart" height="280"></canvas></div>
  </div>
  <div class="card">
    <div class="ct">Team Headcount vs Avg Score</div>
    <canvas id="bubbleChart" height="180"></canvas>
  </div>
</section>

<!-- ══ TRENDS ═════════════════════════════════════════════════ -->
<section id="page-trends" class="page">
  <div class="ph">
    <div><div class="ph-title">Sprint <em>Trends</em></div>
    <div class="ph-sub">/ trends · 16-sprint view</div></div>
  </div>
  <div class="g2" style="margin-bottom:1.2rem">
    <div class="card"><div class="ct">Org-wide Commit Velocity</div><canvas id="tCommit" height="220"></canvas></div>
    <div class="card"><div class="ct r">Org-wide Bug Count</div><canvas id="tBug" height="220"></canvas></div>
  </div>
  <div class="g2" style="margin-bottom:1.2rem">
    <div class="card"><div class="ct p">Org-wide PR Volume</div><canvas id="tPR" height="220"></canvas></div>
    <div class="card"><div class="ct y">Code Coverage %</div><canvas id="tCov" height="220"></canvas></div>
  </div>
  <div class="card">
    <div class="ct">Monthly Commit Activity (All Teams)</div>
    <canvas id="monthlyBar" height="180"></canvas>
  </div>
</section>

<!-- ══ DORA METRICS ═══════════════════════════════════════════ -->
<section id="page-dora" class="page">
  <div class="ph">
    <div><div class="ph-title">DORA <em>Metrics</em></div>
    <div class="ph-sub">/ dora · deployment frequency · lead time · MTTR · change failure</div></div>
  </div>
  <div class="g4" id="dora-kpis" style="margin-bottom:1.2rem"></div>
  <div class="g2" style="margin-bottom:1.2rem">
    <div class="card"><div class="ct">Deploy Frequency by Team</div><canvas id="doraDeployBar" height="240"></canvas></div>
    <div class="card"><div class="ct r">MTTR Hours by Team</div><canvas id="doraMTTR" height="240"></canvas></div>
  </div>
  <div class="g2">
    <div class="card"><div class="ct p">Deploy Freq vs MTTR (Scatter)</div><canvas id="doraScatter" height="220"></canvas></div>
    <div class="card"><div class="ct y">Incidents Caused per Developer</div><canvas id="doraIncident" height="220"></canvas></div>
  </div>
</section>

<!-- ══ COMPARE ════════════════════════════════════════════════ -->
<section id="page-compare" class="page">
  <div class="ph">
    <div><div class="ph-title">Developer <em>Compare</em></div>
    <div class="ph-sub">/ compare · select via checkboxes in Developers tab</div></div>
    <button class="btn btn-p" onclick="runCompare()">⚖️ Compare Selected</button>
  </div>
  <div id="compare-result">
    <p style="color:var(--muted);font-size:.84rem">Select 2–5 developers from the Developers tab, then click Compare Selected.</p>
  </div>
</section>

</main>
</div>

<!-- ── DEVELOPER MODAL ────────────────────────────────────────── -->
<div class="overlay" id="dev-overlay" onclick="maybeClose(event)">
  <div class="modal">
    <button class="mc" onclick="closeModal()">✕</button>
    <div id="modal-body"><div class="loading"><span class="spin"></span>Loading…</div></div>
  </div>
</div>

<!-- ── COMPARE FLOAT BAR ──────────────────────────────────────── -->
<div class="cbar" id="cbar">
  <span id="cbar-count" style="font-size:.82rem;color:var(--muted)">0 selected</span>
  <div style="display:flex;gap:.6rem">
    <button class="btn btn-p" onclick="nav('compare');runCompare()">⚖️ Compare Now</button>
    <button class="btn btn-o" onclick="clearCompare()">✕ Clear</button>
  </div>
</div>

<!-- ── SCRIPTS ────────────────────────────────────────────────── -->
<script>
/* ══ STATE ══════════════════════════════════════════════════════ */
let allDevs = [], kpiData = {}, teamsData = [], lbData = [];
let selected = new Set();
let charts   = {};

const TEAM_COLORS = {
  Backend:'rgba(61,255,192,.75)', Frontend:'rgba(108,99,255,.75)',
  DevOps:'rgba(255,209,102,.75)', QA:'rgba(255,95,126,.75)',
  Mobile:'rgba(79,195,247,.75)', Data:'rgba(255,166,77,.75)'
};
const TIER_COLORS = ['rgba(255,95,126,.7)','rgba(255,209,102,.6)','rgba(108,99,255,.6)','rgba(61,255,192,.7)'];

/* ══ HELPERS ════════════════════════════════════════════════════ */
async function api(path, opts){
  const r = await fetch(path, opts);
  return r.json();
}
function dc(id){ if(charts[id]){charts[id].destroy();delete charts[id];} }
function avg(arr){ return arr.reduce((a,b)=>a+b,0)/arr.length; }
const chartDef = {
  responsive:true,
  plugins:{legend:{display:false}},
  scales:{
    y:{grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
    x:{grid:{display:false},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}}
  }
};

/* ══ NAVIGATION ═════════════════════════════════════════════════ */
function nav(page){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n=>n.classList.remove('active'));
  document.getElementById('page-'+page).classList.add('active');
  document.querySelectorAll('.nav-item').forEach(n=>{
    if(n.textContent.trim().toLowerCase().startsWith(page.substring(0,4).toLowerCase()))
      n.classList.add('active');
  });
  if(page==='dashboard')  loadDashboard();
  if(page==='developers') loadDevelopers();
  if(page==='leaderboard')loadLeaderboard();
  if(page==='teams')      loadTeams();
  if(page==='trends')     loadTrends();
  if(page==='dora')       loadDORA();
}

/* ══ DASHBOARD ══════════════════════════════════════════════════ */
async function loadDashboard(){
  const kpi = await api('/api/kpi');
  kpiData = kpi;

  document.getElementById('kpi-strip').innerHTML = [
    {l:'Developers',    v:kpi.total_developers, d:'across 6 teams',    c:''},
    {l:'Avg Score',     v:kpi.avg_performance,  d:'out of 100',        c:'p'},
    {l:'Avg Commits',   v:kpi.avg_commits,      d:'per sprint',        c:'y'},
    {l:'Avg PRs',       v:kpi.avg_prs,          d:'per sprint',        c:'b'},
    {l:'Avg Bugs',      v:kpi.avg_bugs,         d:'per sprint',        c:'r'},
    {l:'Code Coverage', v:kpi.avg_coverage+'%', d:'avg test coverage', c:''},
    {l:'Deploy Freq',   v:kpi.avg_deploy_freq,  d:'deploys / week',    c:'y'},
    {l:'At Risk',       v:kpi.at_risk.length,   d:'below threshold',   c:'r'},
  ].map(k=>`<div class="kpi ${k.c}">
    <div class="kpi-l">${k.l}</div>
    <div class="kpi-v">${k.v}</div>
    <div class="kpi-d">${k.d}</div>
  </div>`).join('');

  /* Team bar */
  const teams = await api('/api/teams');
  teamsData = teams.teams;
  dc('teamBarChart');
  charts.teamBarChart = new Chart(document.getElementById('teamBarChart'),{
    type:'bar',
    data:{labels:teamsData.map(t=>t.team),
      datasets:[{data:teamsData.map(t=>t.avg_score),
        backgroundColor:teamsData.map(t=>TEAM_COLORS[t.team]||'rgba(61,255,192,.5)'),
        borderColor:'transparent',borderRadius:7}]},
    options:{...chartDef,plugins:{legend:{display:false}},scales:{...chartDef.scales,y:{...chartDef.scales.y,max:100}}}
  });

  /* Tier doughnut */
  dc('tierDoughnut');
  charts.tierDoughnut = new Chart(document.getElementById('tierDoughnut'),{
    type:'doughnut',
    data:{labels:['At Risk (<40)','Low (40-60)','Good (60-80)','Excellent (80+)'],
      datasets:[{data:[kpi.tiers['At Risk'],kpi.tiers['Low'],kpi.tiers['Good'],kpi.tiers['Excellent']],
        backgroundColor:TIER_COLORS,borderColor:'transparent'}]},
    options:{cutout:'68%',responsive:true,
      plugins:{legend:{position:'right',labels:{color:'#dde3f0',font:{family:'DM Mono',size:9},boxWidth:10,padding:10}}}}
  });

  /* Scatter: commits vs bugs */
  const devs = await api('/api/developers');
  allDevs = devs.developers;
  dc('scatterChart');
  charts.scatterChart = new Chart(document.getElementById('scatterChart'),{
    type:'scatter',
    data:{datasets:[{label:'Developer',
      data:allDevs.map(d=>({x:d.metrics.avg_commits,y:d.metrics.avg_bugs,name:d.name})),
      backgroundColor:'rgba(108,99,255,.55)',pointRadius:5,pointHoverRadius:7}]},
    options:{responsive:true,
      plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>
        `${c.raw.name}: ${c.raw.x} commits, ${c.raw.y} bugs`}}},
      scales:{
        x:{title:{display:true,text:'Avg Commits',color:'#5a6580',font:{family:'DM Mono',size:9}},
           grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
        y:{title:{display:true,text:'Avg Bugs',color:'#5a6580',font:{family:'DM Mono',size:9}},
           grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
      }}
  });

  /* Org avg commit per sprint line */
  const sprints = devs.developers[0].sprints;
  const orgCommits = sprints.map((_,i)=>
    Math.round(avg(devs.developers.map(d=>d.commits_t[i]))*10)/10
  );
  dc('orgLineChart');
  charts.orgLineChart = new Chart(document.getElementById('orgLineChart'),{
    type:'line',
    data:{labels:sprints,datasets:[{data:orgCommits,borderColor:'rgba(61,255,192,.8)',
      backgroundColor:'rgba(61,255,192,.08)',fill:true,tension:.4,borderWidth:2,pointRadius:3}]},
    options:{...chartDef}
  });

  /* Top + At Risk */
  document.getElementById('top-list').innerHTML = kpi.top_performers.map((d,i)=>`
    <div class="lb-row" onclick="openDev(${d.id})">
      <div class="lb-rk ${['g1','g2','g3'][i]}">${['🥇','🥈','🥉'][i]}</div>
      <div class="av">${d.avatar}</div>
      <div class="lb-name"><div class="lb-nm">${d.name}</div><div class="lb-tm">${d.team}</div></div>
      <div class="sb-wrap"><div class="sb"><div class="sb-f" style="width:${d.score}%"></div></div>
        <div class="sb-n">${d.score}</div></div>
    </div>`).join('');

  document.getElementById('risk-list').innerHTML = kpi.at_risk.length
    ? kpi.at_risk.map(d=>`
        <div class="lb-row" onclick="openDev(${d.id})">
          <div class="av" style="background:linear-gradient(135deg,var(--a3),#ff9a9a)">${d.avatar}</div>
          <div class="lb-name"><div class="lb-nm">${d.name}</div><div class="lb-tm">${d.team}</div></div>
          <span class="badge br">${d.score}</span>
        </div>`).join('')
    : '<p style="color:var(--muted);font-size:.82rem;padding:.75rem 0">🎉 No developers at risk!</p>';
}

/* ══ DEVELOPERS ═════════════════════════════════════════════════ */
async function loadDevelopers(){
  if(!allDevs.length){
    const data = await api('/api/developers');
    allDevs = data.developers;
  }
  renderTable(allDevs);
}

function filterDevs(){
  const s   = document.getElementById('dev-search').value.toLowerCase();
  const tf  = document.getElementById('tf').value;
  const lf  = document.getElementById('lf').value;
  const sf  = document.getElementById('sf').value;
  let devs  = [...allDevs];
  if(s)  devs = devs.filter(d=>d.name.toLowerCase().includes(s)||d.team.toLowerCase().includes(s));
  if(tf) devs = devs.filter(d=>d.team===tf);
  if(lf) devs = devs.filter(d=>d.seniority===lf);
  devs.sort((a,b)=>{
    if(sf==='performance_score') return b.performance_score - a.performance_score;
    if(sf==='avg_commits')  return b.metrics.avg_commits - a.metrics.avg_commits;
    if(sf==='avg_bugs')     return a.metrics.avg_bugs   - b.metrics.avg_bugs;
    return a.name.localeCompare(b.name);
  });
  renderTable(devs);
}

const SBADGE = {Junior:'bx',Mid:'bp',Senior:'bg',Lead:'by',Principal:'br'};
const TBADGE = {Backend:'bg',Frontend:'bp',DevOps:'by',QA:'br',Mobile:'bb',Data:'bx'};
const TREND_ICON = {up:'▲ <span class="up">up</span>',down:'▼ <span class="down">down</span>',flat:'— <span class="flat">flat</span>'};

function renderTable(devs){
  document.getElementById('dev-tbody').innerHTML = devs.map(d=>`
    <tr>
      <td><input type="checkbox" class="cck" ${selected.has(d.id)?'checked':''}
            onchange="toggleSel(${d.id},this)"/></td>
      <td>
        <div style="display:flex;align-items:center;gap:.65rem">
          <div class="av">${d.avatar}</div>
          <div>
            <div style="font-weight:700;font-size:.85rem">${d.name}</div>
            <div style="font-size:.68rem;color:var(--muted);font-family:var(--mono)">${d.yoe}y exp</div>
          </div>
        </div>
      </td>
      <td><span class="badge ${TBADGE[d.team]||'bx'}">${d.team}</span></td>
      <td><span class="badge ${SBADGE[d.seniority]||'bx'}">${d.seniority}</span></td>
      <td><div class="sb-wrap"><div class="sb"><div class="sb-f" style="width:${d.performance_score}%"></div></div>
          <div class="sb-n">${d.performance_score}</div></div></td>
      <td style="font-family:var(--mono);font-size:.8rem">${d.metrics.avg_commits}</td>
      <td style="font-family:var(--mono);font-size:.8rem">${d.metrics.avg_prs}</td>
      <td style="font-family:var(--mono);font-size:.8rem;color:var(--a3)">${d.metrics.avg_bugs}</td>
      <td style="font-family:var(--mono);font-size:.8rem">${d.metrics.code_coverage}%</td>
      <td style="font-size:.78rem">${TREND_ICON[d.trend]||''}</td>
      <td><button class="btn btn-o" style="padding:.3rem .65rem;font-size:.72rem"
            onclick="openDev(${d.id})">View →</button></td>
    </tr>`).join('');
}

/* ══ DEV DETAIL MODAL ═══════════════════════════════════════════ */
async function openDev(id){
  document.getElementById('dev-overlay').classList.add('open');
  document.getElementById('modal-body').innerHTML = '<div class="loading"><span class="spin"></span>Loading…</div>';
  const d = await api('/api/developer/'+id);

  const skillHtml = Object.entries(d.skills).map(([k,v])=>`
    <div style="margin-bottom:.6rem">
      <div style="display:flex;justify-content:space-between;font-size:.75rem;margin-bottom:.2rem">
        <span>${k}</span><span style="font-family:var(--mono)">${v}</span>
      </div>
      <div class="sb"><div class="sb-f" style="width:${v}%"></div></div>
    </div>`).join('');

  document.getElementById('modal-body').innerHTML = `
    <div style="display:flex;align-items:center;gap:1.1rem;margin-bottom:1.5rem;flex-wrap:wrap">
      <div class="av lg">${d.avatar}</div>
      <div style="flex:1">
        <h2 style="font-size:1.25rem;font-weight:900">${d.name}</h2>
        <div style="color:var(--muted);font-size:.78rem;margin:.15rem 0">${d.email}</div>
        <div style="display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.4rem">
          <span class="badge ${TBADGE[d.team]||'bx'}">${d.team}</span>
          <span class="badge ${SBADGE[d.seniority]||'bx'}">${d.seniority}</span>
          <span class="badge bx">Joined ${d.joined}</span>
          <span class="badge bx">${d.yoe}y exp</span>
        </div>
      </div>
      <div style="text-align:right">
        <div style="font-size:2.4rem;font-weight:900;color:var(--accent)">${d.performance_score}</div>
        <div style="font-size:.6rem;color:var(--muted);font-family:var(--mono)">PERFORMANCE SCORE</div>
      </div>
    </div>

    <div class="g2" style="margin-bottom:1.2rem">
      <div><div class="ct">Commit Trend (16 Sprints)</div><canvas id="mc1" height="160"></canvas></div>
      <div><div class="ct r">Bug Trend</div><canvas id="mc2" height="160"></canvas></div>
    </div>
    <div class="g2" style="margin-bottom:1.2rem">
      <div><div class="ct p">PR Volume</div><canvas id="mc3" height="160"></canvas></div>
      <div><div class="ct y">Code Coverage %</div><canvas id="mc4" height="160"></canvas></div>
    </div>
    <div class="g2" style="margin-bottom:1.2rem">
      <div><div class="ct">Key Metrics</div>
        <table class="tbl">
          <tr><td style="color:var(--muted)">Avg Commits/Sprint</td><td style="font-family:var(--mono)">${d.metrics.avg_commits}</td></tr>
          <tr><td style="color:var(--muted)">Avg PRs/Sprint</td><td style="font-family:var(--mono)">${d.metrics.avg_prs}</td></tr>
          <tr><td style="color:var(--muted)">Avg Bugs/Sprint</td><td style="font-family:var(--mono);color:var(--a3)">${d.metrics.avg_bugs}</td></tr>
          <tr><td style="color:var(--muted)">Code Coverage</td><td style="font-family:var(--mono)">${d.metrics.code_coverage}%</td></tr>
          <tr><td style="color:var(--muted)">Review Score</td><td style="font-family:var(--mono)">${d.metrics.avg_review_score}</td></tr>
          <tr><td style="color:var(--muted)">PR Merge Rate</td><td style="font-family:var(--mono)">${d.metrics.pr_merge_rate}%</td></tr>
          <tr><td style="color:var(--muted)">Deploy Freq/wk</td><td style="font-family:var(--mono)">${d.metrics.deploy_freq}</td></tr>
          <tr><td style="color:var(--muted)">MTTR (hours)</td><td style="font-family:var(--mono)">${d.metrics.mttr_hours}</td></tr>
          <tr><td style="color:var(--muted)">Reviews Given</td><td style="font-family:var(--mono)">${d.metrics.code_review_given}</td></tr>
          <tr><td style="color:var(--muted)">Incidents Caused</td><td style="font-family:var(--mono);color:var(--a3)">${d.metrics.incidents_caused}</td></tr>
        </table>
      </div>
      <div><div class="ct p">Skill Levels</div>${skillHtml}</div>
    </div>
    <div><div class="ct y">Monthly Commits</div><canvas id="mc5" height="140"></canvas></div>
  `;

  const mkLine = (id,data,color,fill=true)=>{
    dc(id);charts[id]=new Chart(document.getElementById(id),{type:'line',
      data:{labels:d.sprints,datasets:[{data,borderColor:color,
        backgroundColor:color.replace(/[\d.]+\)$/,'0.08)'),
        borderWidth:2,pointRadius:2,tension:.4,fill}]},
      options:{...chartDef,plugins:{legend:{display:false}}}});
  };
  mkLine('mc1',d.commits_t,'rgba(61,255,192,.85)');
  mkLine('mc2',d.bugs_t,'rgba(255,95,126,.85)');
  mkLine('mc3',d.prs_t,'rgba(108,99,255,.85)');
  mkLine('mc4',d.coverage_t,'rgba(255,209,102,.85)');

  const months = d.monthly_commits.map(m=>m.month);
  const mvals  = d.monthly_commits.map(m=>m.commits);
  dc('mc5');
  charts.mc5 = new Chart(document.getElementById('mc5'),{type:'bar',
    data:{labels:months,datasets:[{data:mvals,backgroundColor:'rgba(255,209,102,.55)',
      borderColor:'transparent',borderRadius:5}]},
    options:{...chartDef,plugins:{legend:{display:false}}}});
}

function closeModal(){document.getElementById('dev-overlay').classList.remove('open')}
function maybeClose(e){if(e.target.classList.contains('overlay'))closeModal()}

/* ══ LEADERBOARD ════════════════════════════════════════════════ */
async function loadLeaderboard(){
  const data = await api('/api/leaderboard');
  lbData = data.leaderboard;

  document.getElementById('lb-list').innerHTML =
    `<div class="ct">All 40 Developers Ranked</div>` +
    lbData.map(d=>`
      <div class="lb-row" onclick="openDev(${d.id})">
        <div class="lb-rk ${d.rank<=3?['g1','g2','g3'][d.rank-1]:''}">${d.rank}</div>
        <div class="av">${d.avatar}</div>
        <div class="lb-name"><div class="lb-nm">${d.name}</div>
          <div class="lb-tm">${d.team} · ${d.seniority}</div></div>
        <div class="sb-wrap" style="width:100px">
          <div class="sb"><div class="sb-f" style="width:${d.score}%"></div></div>
          <div class="sb-n">${d.score}</div>
        </div>
        <span class="${d.trend==='up'?'up':d.trend==='down'?'down':'flat'}" style="font-size:.75rem">
          ${d.trend==='up'?'▲':d.trend==='down'?'▼':'—'}
        </span>
      </div>`).join('');

  const top10 = lbData.slice(0,10);
  dc('lbBarChart');
  charts.lbBarChart = new Chart(document.getElementById('lbBarChart'),{type:'bar',
    data:{labels:top10.map(d=>d.name.split(' ')[0]),
      datasets:[{data:top10.map(d=>d.score),
        backgroundColor:top10.map((_,i)=>i===0?'rgba(255,209,102,.85)':i===1?'rgba(168,178,190,.7)':i===2?'rgba(176,124,62,.75)':'rgba(61,255,192,.45)'),
        borderColor:'transparent',borderRadius:7}]},
    options:{indexAxis:'y',...chartDef,scales:{
      x:{max:100,grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
      y:{grid:{display:false},ticks:{color:'#dde3f0',font:{family:'Outfit',size:11}}}}}
  });

  /* Seniority pie */
  const senMap={};
  lbData.forEach(d=>{senMap[d.seniority]=(senMap[d.seniority]||0)+1});
  dc('seniorityPie');
  charts.seniorityPie = new Chart(document.getElementById('seniorityPie'),{type:'pie',
    data:{labels:Object.keys(senMap),datasets:[{data:Object.values(senMap),
      backgroundColor:['rgba(61,255,192,.7)','rgba(108,99,255,.7)','rgba(255,209,102,.7)',
                       'rgba(255,95,126,.7)','rgba(79,195,247,.7)'],
      borderColor:'transparent'}]},
    options:{responsive:true,plugins:{legend:{position:'right',
      labels:{color:'#dde3f0',font:{family:'DM Mono',size:9},boxWidth:10,padding:8}}}}
  });
}

/* ══ TEAMS ══════════════════════════════════════════════════════ */
async function loadTeams(){
  if(!teamsData.length){const t=await api('/api/teams');teamsData=t.teams;}

  document.getElementById('team-cards').innerHTML = teamsData.map(t=>`
    <div class="team-card">
      <div class="tc-name" style="color:${TEAM_COLORS[t.team]||'var(--accent)'}">${t.team}</div>
      <div style="font-size:.7rem;color:var(--muted);margin-bottom:.65rem">${t.headcount} developers</div>
      <div class="sb-wrap" style="margin-bottom:.65rem">
        <div class="sb"><div class="sb-f" style="width:${t.avg_score}%;background:${TEAM_COLORS[t.team]||'var(--accent)'}"></div></div>
        <div class="sb-n">${t.avg_score}</div>
      </div>
      <div style="display:flex;gap:1rem;font-size:.75rem">
        <div><div style="color:var(--muted);font-size:.62rem">COMMITS</div>
          <div style="font-family:var(--mono)">${t.avg_commits}</div></div>
        <div><div style="color:var(--muted);font-size:.62rem">PRs</div>
          <div style="font-family:var(--mono)">${t.avg_prs}</div></div>
        <div><div style="color:var(--muted);font-size:.62rem">BUGS</div>
          <div style="font-family:var(--mono);color:var(--a3)">${t.avg_bugs}</div></div>
        <div><div style="color:var(--muted);font-size:.62rem">COV%</div>
          <div style="font-family:var(--mono)">${t.avg_coverage}</div></div>
      </div>
    </div>`).join('');

  /* Radar */
  dc('radarChart');
  charts.radarChart = new Chart(document.getElementById('radarChart'),{type:'radar',
    data:{labels:teamsData.map(t=>t.team),datasets:[
      {label:'Avg Score',data:teamsData.map(t=>t.avg_score),
        borderColor:'rgba(61,255,192,.8)',backgroundColor:'rgba(61,255,192,.1)',
        pointBackgroundColor:'rgba(61,255,192,.9)'},
      {label:'Avg Commits×1.5',data:teamsData.map(t=>Math.min(t.avg_commits*1.5,100)),
        borderColor:'rgba(108,99,255,.8)',backgroundColor:'rgba(108,99,255,.1)',
        pointBackgroundColor:'rgba(108,99,255,.9)'},
      {label:'Avg PRs×5',data:teamsData.map(t=>Math.min(t.avg_prs*5,100)),
        borderColor:'rgba(255,209,102,.8)',backgroundColor:'rgba(255,209,102,.1)',
        pointBackgroundColor:'rgba(255,209,102,.9)'},
    ]},
    options:{responsive:true,plugins:{legend:{labels:{color:'#dde3f0',font:{family:'DM Mono',size:9}}}},
      scales:{r:{grid:{color:'rgba(255,255,255,.06)'},angleLines:{color:'rgba(255,255,255,.06)'},
        ticks:{display:false},pointLabels:{color:'#dde3f0',font:{family:'Outfit',size:11}}}}}
  });

  /* Bug bar */
  dc('bugBarChart');
  charts.bugBarChart = new Chart(document.getElementById('bugBarChart'),{type:'bar',
    data:{labels:teamsData.map(t=>t.team),
      datasets:[{data:teamsData.map(t=>t.avg_bugs),
        backgroundColor:'rgba(255,95,126,.6)',borderColor:'transparent',borderRadius:6}]},
    options:{...chartDef,plugins:{legend:{display:false}}}
  });

  /* Bubble: headcount vs score */
  dc('bubbleChart');
  charts.bubbleChart = new Chart(document.getElementById('bubbleChart'),{type:'bubble',
    data:{datasets:teamsData.map(t=>({label:t.team,
      data:[{x:t.headcount,y:t.avg_score,r:t.avg_prs*1.5+4}],
      backgroundColor:(TEAM_COLORS[t.team]||'rgba(61,255,192,.5)').replace('.75',',.55'),
      borderColor:'transparent'}))},
    options:{responsive:true,
      plugins:{legend:{labels:{color:'#dde3f0',font:{family:'DM Mono',size:9}}}},
      scales:{
        x:{title:{display:true,text:'Headcount',color:'#5a6580',font:{family:'DM Mono',size:9}},
           grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
        y:{title:{display:true,text:'Avg Score',color:'#5a6580',font:{family:'DM Mono',size:9}},
           grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}},max:100},
      }}
  });
}

/* ══ TRENDS ═════════════════════════════════════════════════════ */
async function loadTrends(){
  if(!allDevs.length){const d=await api('/api/developers');allDevs=d.developers;}
  const sprints = allDevs[0].sprints;
  const mkAvgSeries = key => sprints.map((_,i)=>
    Math.round(avg(allDevs.map(d=>d[key][i]))*10)/10);

  const mkLineChart = (id,data,color,label='')=>{
    dc(id);charts[id]=new Chart(document.getElementById(id),{type:'line',
      data:{labels:sprints,datasets:[{label,data,borderColor:color,
        backgroundColor:color.replace(/[\d.]+\)$/,'0.07)'),
        borderWidth:2,fill:true,tension:.4,pointRadius:3}]},
      options:{...chartDef,plugins:{legend:{display:false}}}});
  };

  mkLineChart('tCommit', mkAvgSeries('commits_t'), 'rgba(61,255,192,.85)',  'Commits');
  mkLineChart('tBug',    mkAvgSeries('bugs_t'),    'rgba(255,95,126,.85)',  'Bugs');
  mkLineChart('tPR',     mkAvgSeries('prs_t'),     'rgba(108,99,255,.85)', 'PRs');
  mkLineChart('tCov',    mkAvgSeries('coverage_t'),'rgba(255,209,102,.85)','Coverage');

  /* Monthly stacked bar by team */
  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const teamNames = [...new Set(allDevs.map(d=>d.team))];
  const teamDatasets = teamNames.map(t=>({
    label:t,
    data: months.map((_,mi)=>
      Math.round(avg(allDevs.filter(d=>d.team===t).map(d=>d.monthly_commits[mi].commits)))),
    backgroundColor: TEAM_COLORS[t]||'rgba(61,255,192,.5)',
    borderColor:'transparent', borderRadius:4, borderSkipped:false,
  }));
  dc('monthlyBar');
  charts.monthlyBar = new Chart(document.getElementById('monthlyBar'),{type:'bar',
    data:{labels:months,datasets:teamDatasets},
    options:{...chartDef,plugins:{legend:{labels:{color:'#dde3f0',font:{family:'DM Mono',size:9}}}},
      scales:{x:{stacked:true,grid:{display:false},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
              y:{stacked:true,grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}}}}
  });
}

/* ══ DORA ═══════════════════════════════════════════════════════ */
async function loadDORA(){
  if(!allDevs.length){const d=await api('/api/developers');allDevs=d.developers;}
  if(!teamsData.length){const t=await api('/api/teams');teamsData=t.teams;}

  const avgDeploy = Math.round(avg(allDevs.map(d=>d.metrics.deploy_freq))*10)/10;
  const avgMTTR   = Math.round(avg(allDevs.map(d=>d.metrics.mttr_hours))*10)/10;
  const avgInc    = Math.round(avg(allDevs.map(d=>d.metrics.incidents_caused))*10)/10;
  const avgCRev   = Math.round(avg(allDevs.map(d=>d.metrics.code_review_given))*10)/10;

  document.getElementById('dora-kpis').innerHTML = [
    {l:'Deploy Freq/wk', v:avgDeploy, d:'org average',      c:''},
    {l:'MTTR (hours)',   v:avgMTTR,   d:'mean time to recover', c:'r'},
    {l:'Avg Incidents',  v:avgInc,    d:'per developer',    c:'r'},
    {l:'Code Reviews',   v:avgCRev,   d:'reviews given avg',c:'p'},
  ].map(k=>`<div class="kpi ${k.c}">
    <div class="kpi-l">${k.l}</div>
    <div class="kpi-v">${k.v}</div>
    <div class="kpi-d">${k.d}</div>
  </div>`).join('');

  const teamNames = teamsData.map(t=>t.team);
  const byTeam = key => teamNames.map(t=>
    Math.round(avg(allDevs.filter(d=>d.team===t).map(d=>d.metrics[key]))*10)/10);

  dc('doraDeployBar');
  charts.doraDeployBar = new Chart(document.getElementById('doraDeployBar'),{type:'bar',
    data:{labels:teamNames,datasets:[{label:'Deploy Freq',data:byTeam('deploy_freq'),
      backgroundColor:teamNames.map(t=>TEAM_COLORS[t]||'rgba(61,255,192,.5)'),
      borderColor:'transparent',borderRadius:7}]},
    options:{...chartDef,plugins:{legend:{display:false}}}
  });

  dc('doraMTTR');
  charts.doraMTTR = new Chart(document.getElementById('doraMTTR'),{type:'bar',
    data:{labels:teamNames,datasets:[{label:'MTTR (h)',data:byTeam('mttr_hours'),
      backgroundColor:'rgba(255,95,126,.6)',borderColor:'transparent',borderRadius:7}]},
    options:{...chartDef,plugins:{legend:{display:false}}}
  });

  /* Scatter: deploy vs mttr */
  dc('doraScatter');
  charts.doraScatter = new Chart(document.getElementById('doraScatter'),{type:'scatter',
    data:{datasets:[{label:'Developer',
      data:allDevs.map(d=>({x:d.metrics.deploy_freq,y:d.metrics.mttr_hours,n:d.name})),
      backgroundColor:'rgba(108,99,255,.55)',pointRadius:5}]},
    options:{responsive:true,
      plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>`${c.raw.n}: ${c.raw.x}/wk deploy, ${c.raw.y}h MTTR`}}},
      scales:{
        x:{title:{display:true,text:'Deploy Freq/wk',color:'#5a6580',font:{family:'DM Mono',size:9}},
           grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
        y:{title:{display:true,text:'MTTR (hours)',color:'#5a6580',font:{family:'DM Mono',size:9}},
           grid:{color:'rgba(255,255,255,.04)'},ticks:{color:'#5a6580',font:{family:'DM Mono',size:9}}},
      }}
  });

  /* Incidents per dev (top 15) */
  const sorted = [...allDevs].sort((a,b)=>b.metrics.incidents_caused-a.metrics.incidents_caused).slice(0,15);
  dc('doraIncident');
  charts.doraIncident = new Chart(document.getElementById('doraIncident'),{type:'bar',
    data:{labels:sorted.map(d=>d.name.split(' ')[0]),
      datasets:[{data:sorted.map(d=>d.metrics.incidents_caused),
        backgroundColor:'rgba(255,209,102,.65)',borderColor:'transparent',borderRadius:6}]},
    options:{...chartDef,plugins:{legend:{display:false}}}
  });
}

/* ══ COMPARE ════════════════════════════════════════════════════ */
function toggleSel(id, el){
  if(el.checked) selected.add(id); else selected.delete(id);
  document.getElementById('cbar-count').textContent = selected.size+' selected';
  document.getElementById('cbar').classList.toggle('open', selected.size>0);
}
function clearCompare(){
  selected.clear();
  document.querySelectorAll('.cck').forEach(c=>c.checked=false);
  document.getElementById('cbar').classList.remove('open');
}

async function runCompare(){
  const ids=[...selected];
  if(!ids.length){
    document.getElementById('compare-result').innerHTML=
      '<p style="color:var(--muted)">Select developers from the Developers tab first.</p>';
    return;
  }
  const data = await api('/api/compare', {method:'POST',
    headers:{'Content-Type':'application/json'},body:JSON.stringify({ids})});
  const devs = data.developers;

  const MKEYS  = ['avg_commits','avg_prs','avg_bugs','avg_review_score',
                  'code_coverage','deploy_freq','mttr_hours','pr_merge_rate',
                  'incidents_caused','code_review_given'];
  const MLABELS= ['Commits','PRs','Bugs','Review Score','Coverage %',
                  'Deploy/wk','MTTR(h)','PR Merge %','Incidents','Reviews Given'];
  const LOWER_BETTER = new Set(['avg_bugs','mttr_hours','incidents_caused']);

  document.getElementById('compare-result').innerHTML = `
    <div class="card" style="margin-bottom:1.2rem;overflow-x:auto">
      <div class="ct">Side-by-Side Metrics</div>
      <table class="tbl">
        <thead><tr><th>Metric</th>${devs.map(d=>`<th>${d.name}</th>`).join('')}</tr></thead>
        <tbody>${MKEYS.map((k,i)=>`<tr>
          <td style="color:var(--muted);font-family:var(--mono);font-size:.72rem">${MLABELS[i]}</td>
          ${devs.map(d=>{
            const v=d.metrics[k];
            const best = LOWER_BETTER.has(k)
              ? Math.min(...devs.map(x=>x.metrics[k]))
              : Math.max(...devs.map(x=>x.metrics[k]));
            return `<td style="font-family:var(--mono);${v===best?'color:var(--accent);font-weight:700':''}">${v}</td>`;
          }).join('')}
        </tr>`).join('')}</tbody>
      </table>
    </div>
    <div class="g2">
      <div class="card"><div class="ct">Performance Score</div><canvas id="cmp1" height="180"></canvas></div>
      <div class="card"><div class="ct r">Commits vs Bugs Radar</div><canvas id="cmp2" height="180"></canvas></div>
    </div>
  `;

  const pal=['rgba(61,255,192,.75)','rgba(108,99,255,.75)','rgba(255,209,102,.75)',
             'rgba(255,95,126,.75)','rgba(79,195,247,.75)'];
  dc('cmp1');
  charts.cmp1 = new Chart(document.getElementById('cmp1'),{type:'bar',
    data:{labels:devs.map(d=>d.name.split(' ')[0]),
      datasets:[{data:devs.map(d=>d.performance_score),
        backgroundColor:pal,borderColor:'transparent',borderRadius:8}]},
    options:{...chartDef,scales:{...chartDef.scales,y:{...chartDef.scales.y,max:100}},
      plugins:{legend:{display:false}}}
  });

  dc('cmp2');
  charts.cmp2 = new Chart(document.getElementById('cmp2'),{type:'radar',
    data:{labels:['Score','Commits','PRs','Coverage','Reviews','Deploy'],
      datasets:devs.map((d,i)=>({label:d.name.split(' ')[0],
        data:[d.performance_score,Math.min(d.metrics.avg_commits*1.5,100),
              Math.min(d.metrics.avg_prs*6,100),d.metrics.code_coverage,
              Math.min(d.metrics.code_review_given*1.5,100),Math.min(d.metrics.deploy_freq*7,100)],
        borderColor:pal[i],backgroundColor:pal[i].replace('.75',',.12)'),
        pointBackgroundColor:pal[i]}))},
    options:{responsive:true,plugins:{legend:{labels:{color:'#dde3f0',font:{family:'DM Mono',size:9}}}},
      scales:{r:{grid:{color:'rgba(255,255,255,.06)'},angleLines:{color:'rgba(255,255,255,.06)'},
        ticks:{display:false},pointLabels:{color:'#dde3f0',font:{family:'Outfit',size:10}}}}}
  });
}

/* ══ BOOT ═══════════════════════════════════════════════════════ */
loadDashboard();
</script>
</body>
</html>"""


# ══════════════════════════════════════════════════════════════════════
#  HTTP SERVER  (pure stdlib — zero external deps)
# ══════════════════════════════════════════════════════════════════════

class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        """Custom log — cleaner output."""
        print(f"  {self.command} {self.path} → {args[1]}")

    def send_json(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, html):
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length)) if length else {}

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path   = parsed.path.rstrip("/")
        qs     = parse_qs(parsed.query)

        # ── Root ─────────────────────────────────────────────────────
        if path in ("", "/"):
            self.send_html(HTML); return

        # ── /api/kpi ─────────────────────────────────────────────────
        if path == "/api/kpi":
            self.send_json(kpi_overview()); return

        # ── /api/teams ───────────────────────────────────────────────
        if path == "/api/teams":
            self.send_json({"teams": team_summary()}); return

        # ── /api/leaderboard ─────────────────────────────────────────
        if path == "/api/leaderboard":
            self.send_json({"leaderboard": leaderboard()}); return

        # ── /api/developer/<id> ──────────────────────────────────────
        if path.startswith("/api/developer/"):
            try:
                dev_id = int(path.split("/")[-1])
                dev    = DEVELOPERS.get(dev_id)
                if dev: self.send_json(dev)
                else:   self.send_json({"error": "Not found"}, 404)
            except ValueError:
                self.send_json({"error": "Bad id"}, 400)
            return

        # ── /api/developers ──────────────────────────────────────────
        if path == "/api/developers":
            devs   = list(DEVELOPERS.values())
            search = qs.get("search", [""])[0].lower()
            team   = qs.get("team",   [""])[0]
            level  = qs.get("level",  [""])[0]
            sort   = qs.get("sort",   ["performance_score"])[0]

            if search: devs = [d for d in devs if search in d["name"].lower() or search in d["team"].lower()]
            if team:   devs = [d for d in devs if d["team"] == team]
            if level:  devs = [d for d in devs if d["seniority"] == level]

            sort_map = {
                "performance_score": (lambda d: d["performance_score"], True),
                "avg_commits":       (lambda d: d["metrics"]["avg_commits"], True),
                "avg_bugs":          (lambda d: d["metrics"]["avg_bugs"], False),
                "name":              (lambda d: d["name"], False),
            }
            key_fn, reverse = sort_map.get(sort, sort_map["performance_score"])
            devs.sort(key=key_fn, reverse=reverse)

            self.send_json({"developers": devs, "total": len(devs)}); return

        self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")

        # ── /api/compare ─────────────────────────────────────────────
        if path == "/api/compare":
            body = self.read_body()
            ids  = body.get("ids", [])
            devs = [DEVELOPERS[i] for i in ids if i in DEVELOPERS]
            self.send_json({"developers": devs}); return

        self.send_json({"error": "Not found"}, 404)


# ══════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    HOST, PORT = "localhost", 8080
    server = HTTPServer((HOST, PORT), Handler)

    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║       DevPulse — Developer Performance Analytics         ║")
    print("║       No pip install required · Pure Python stdlib       ║")
    print("╠══════════════════════════════════════════════════════════╣")
    print(f"║  ✓  Server  →  http://{HOST}:{PORT:<34}║")
    print(f"║  ✓  40 developers · 6 teams · 16 sprints                ║")
    print(f"║  ✓  15+ charts across 7 pages                           ║")
    print("║  ✗  Press  CTRL + C  to stop                             ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server stopped.")
        sys.exit(0)
