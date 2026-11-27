import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


def simulate_scenario(
    starting_cash: float,
    starting_mrr: float,
    arpu: float,
    fixed_expenses: float,
    variable_cost_pct: float,
    monthly_marketing_spend: float,
    cac: float,
    monthly_churn_pct: float,
    months: int = 24,
) -> dict:
    """
    Simulates month-by-month cash flow, MRR growth, customer churn,
    break-even timeline, and cash runway across a 24-month horizon.
    """
    cash = starting_cash
    mrr = starting_mrr
    customers = mrr / max(arpu, 1.0)
    churn_rate = monthly_churn_pct / 100.0
    var_rate = variable_cost_pct / 100.0

    cash_curve = []
    mrr_curve = []
    burn_curve = []

    runway_months = None
    breakeven_month = None

    for month in range(1, months + 1):
        # Customer acquisition and churn dynamics
        new_customers = monthly_marketing_spend / max(cac, 1.0)
        churned_customers = customers * churn_rate
        customers = max(0.0, customers + new_customers - churned_customers)

        mrr = customers * arpu
        gross_profit = mrr * (1.0 - var_rate)
        total_expenses = fixed_expenses + monthly_marketing_spend + (mrr * var_rate)
        net_cash_flow = mrr - total_expenses  # Positive = profitable, Negative = burning cash
        net_burn = max(0.0, -net_cash_flow)

        cash += net_cash_flow

        if breakeven_month is None and net_cash_flow >= 0:
            breakeven_month = month

        if runway_months is None and cash <= 0:
            runway_months = month

        cash_curve.append(round(cash, 2))
        mrr_curve.append(round(mrr, 2))
        burn_curve.append(round(net_burn, 2))

    return {
        "cash_curve": cash_curve,
        "mrr_curve": mrr_curve,
        "burn_curve": burn_curve,
        "runway_months": runway_months if runway_months is not None else "24+ (Sustainable)",
        "breakeven_month": f"Month {breakeven_month}" if breakeven_month is not None else "Beyond 24 Mos",
        "ending_cash": round(cash, 2),
        "ending_mrr": round(mrr, 2),
    }


def run_financial_model(params: dict) -> dict:
    """
    Executes Base, Best, and Worst case scenarios alongside unit economics
    (LTV, CAC, LTV:CAC, CAC Payback) and rule-based financial advisories.
    """
    starting_cash = float(params.get("starting_cash", 250000))
    starting_mrr = float(params.get("starting_mrr", 18000))
    arpu = float(params.get("arpu", 150))
    fixed_expenses = float(params.get("fixed_expenses", 24000))
    variable_cost_pct = float(params.get("variable_cost_pct", 20))
    monthly_marketing_spend = float(params.get("monthly_marketing_spend", 6000))
    cac = float(params.get("cac", 300))
    monthly_churn_pct = float(params.get("monthly_churn_pct", 4.5))

    # Unit Economics Calculations
    gross_margin = max(0.05, 1.0 - (variable_cost_pct / 100.0))
    churn_decimal = max(0.005, monthly_churn_pct / 100.0)
    ltv = (arpu * gross_margin) / churn_decimal
    ltv_cac_ratio = round(ltv / max(cac, 1.0), 2)
    cac_payback_months = round(cac / max(arpu * gross_margin, 1.0), 1)

    initial_net_burn = max(
        0.0,
        (fixed_expenses + monthly_marketing_spend + starting_mrr * (variable_cost_pct / 100.0))
        - starting_mrr,
    )

    # 1. Base Case (User inputs)
    base_case = simulate_scenario(
        starting_cash,
        starting_mrr,
        arpu,
        fixed_expenses,
        variable_cost_pct,
        monthly_marketing_spend,
        cac,
        monthly_churn_pct,
    )

    # 2. Best Case (20% lower CAC, 25% lower churn, 10% lower fixed overhead)
    best_case = simulate_scenario(
        starting_cash,
        starting_mrr,
        arpu,
        fixed_expenses * 0.90,
        variable_cost_pct,
        monthly_marketing_spend,
        cac * 0.80,
        monthly_churn_pct * 0.75,
    )

    # 3. Worst Case (25% higher CAC, 30% higher churn, 10% higher fixed overhead)
    worst_case = simulate_scenario(
        starting_cash,
        starting_mrr,
        arpu,
        fixed_expenses * 1.10,
        variable_cost_pct,
        monthly_marketing_spend,
        cac * 1.25,
        monthly_churn_pct * 1.30,
    )

    # Rule-Based Financial Advisory Engine
    warnings = []
    recommendations = []

    if ltv_cac_ratio < 3.0:
        warnings.append(
            f"Unhealthy LTV:CAC Ratio ({ltv_cac_ratio}x): Below the 3.0x SaaS benchmark, meaning customer acquisition destroys margin."
        )
        recommendations.append(
            "Pause paid channels with high CAC or increase ARPU via annual upfront billing tiers."
        )
    else:
        recommendations.append(
            f"Strong Unit Economics ({ltv_cac_ratio}x LTV:CAC): Scalable acquisition efficiency supports controlled marketing expansion."
        )

    if cac_payback_months > 12:
        warnings.append(
            f"Slow CAC Payback ({cac_payback_months} months): Takes over a year to recover acquisition outlay, straining working capital."
        )
        recommendations.append(
            "Introduce onboarding setup fees or quarterly prepayment incentives to accelerate cash recovery under 12 months."
        )

    if monthly_churn_pct > 5.0:
        warnings.append(
            f"Elevated Monthly Churn ({monthly_churn_pct}%): High logo attrition caps compounding MRR growth."
        )
        recommendations.append(
            "Audit Day-30 user activation drop-offs and shift customer success focus to at-risk accounts."
        )

    if isinstance(base_case["runway_months"], int) and base_case["runway_months"] <= 12:
        warnings.append(
            f"Critical Cash Runway ({base_case['runway_months']} months): Cash reserves deplete within 12 months under Base Case assumptions."
        )
        recommendations.append(
            f"Trim fixed overhead by 15% (${round(fixed_expenses * 0.15):,}/mo) to extend runway past 15 months before fundraising."
        )

    if not warnings:
        warnings.append("No acute liquidity or unit economics red flags detected in Base Case parameters.")

    return {
        "kpis": {
            "initial_net_burn": round(initial_net_burn, 2),
            "ltv": round(ltv, 2),
            "ltv_cac_ratio": ltv_cac_ratio,
            "cac_payback_months": cac_payback_months,
            "base_runway": base_case["runway_months"],
            "base_breakeven": base_case["breakeven_month"],
        },
        "scenarios": {
            "base": base_case,
            "best": best_case,
            "worst": worst_case,
        },
        "advisory": {
            "warnings": warnings,
            "recommendations": recommendations,
        },
    }


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/api/simulate", methods=["POST"])
def simulate():
    data = request.get_json(force=True)
    try:
        output = run_financial_model(data)
        return jsonify({"status": "success", "data": output})
    except (ValueError, TypeError) as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
