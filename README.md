# FinRunway.ai — Interactive Burn Rate & Unit Economics Simulator

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-green?logo=flask&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4.4-FF6384?logo=chartdotjs&logoColor=white)
![Deployed on Render](https://img.shields.io/badge/Deployed%20on-Render-46E3B7?logo=render&logoColor=white)

**Live Demo:** `https://finrunway-ai.onrender.com` (Hosted on Render free tier; initial wake-up takes ~30 seconds)

![FinRunway.ai Dashboard](screenshots/dashboard.png)

FinRunway.ai is a stateless financial modeling and runway forecasting web application built for startups, founders, and financial analysts. It translates SaaS unit economics and cash-flow sensitivity logic into real-time 24-month projections across Best, Base, and Worst case scenarios.

---

## Core Capabilities


* **Multi-Scenario Cash Runway Engine:** Simulates 24 months of cash reserves, net burn rate, and break-even milestones across Best, Base, and Worst case sensitivity assumptions (CAC, churn, and fixed overhead variance).
* **Unit Economics Calculator:** Automatically computes Gross Lifetime Value (LTV), LTV:CAC ratio, and CAC Payback Period in months.
* **Rule-Based CFO Advisory Engine:** Flags sub-3.0x LTV:CAC ratios, payback periods exceeding 12 months, elevated churn, and sub-12-month cash runways with concrete cost-optimization actions.
* **Zero-Storage Privacy Architecture:** All financial inputs are processed strictly in active server memory with zero database persistence.

---

## System Architecture

```text
[Interactive FinTech Dashboard (Tailwind + Chart.js)]
        │
        ▼  POST /api/simulate (JSON Financial Inputs)
[Flask Financial Modeling Backend]
        │
        ├──► Unit Economics Module (LTV, LTV:CAC, Payback Months)
        ├──► 24-Month Cash Flow Simulator (Best / Base / Worst Cases)
        └──► Rule-Based CFO Risk & Mitigation Engine
        │
        ▼  JSON Curves & Advisory Insights
[Multi-Line Cash Trajectory Visualization]

