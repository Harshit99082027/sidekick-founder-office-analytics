"""
D2C Repeat-Purchase Cohort and Partner Funnel Analyser
SIMULATED DATA ONLY. No real Sidekick, customer, or partner data is used.
Fixed seed for reproducibility. Run: python3 analysis.py
Outputs are written to ./outputs/
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(SEED)

# --- Simulate top-of-funnel sessions by channel, Jan-Jun 2025 cohorts ---
# Channel economics are assumptions chosen to test the method, not market claims.
channels = {
    # sessions, lead_rate, consult_rate|lead, buy_rate|consult, repeat90|buyer, aov_inr, cac_inr
    "Instagram":      (5200, 0.14, 0.42, 0.31, 0.22,  7400,  980),
    "Google Search":  (3600, 0.21, 0.55, 0.44, 0.30,  8600, 1240),
    "Vet Referral":   (1500, 0.58, 0.78, 0.62, 0.46, 11200,  420),
    "Shelter Partner":(1100, 0.49, 0.70, 0.54, 0.41,  9800,  360),
    "Marketplace":    (2800, 0.18, 0.28, 0.38, 0.16,  6900,  760),
}
months = pd.period_range("2025-01", "2025-06", freq="M")
# Slight cohort improvement as onboarding and follow-up mature (simulated).
month_lift = {str(m): 1.0 + 0.03 * i for i, m in enumerate(months)}

rows = []
sid = 0
for month in months:
    for ch, (sessions, lead_r, consult_r, buy_r, repeat_r, aov, cac) in channels.items():
        # Split sessions across months with mild growth, keep channel mix visible.
        n = int(round(sessions / len(months) * (0.88 + 0.05 * list(months).index(month))))
        lift = month_lift[str(month)]
        for _ in range(n):
            sid += 1
            lead = rng.random() < min(lead_r * lift, 0.95)
            consult = bool(lead and rng.random() < min(consult_r * lift, 0.95))
            buyer = bool(consult and rng.random() < min(buy_r * lift, 0.95))
            repeat = bool(buyer and rng.random() < min(repeat_r * lift, 0.95))
            first_value = float(rng.normal(aov, aov * 0.22)) if buyer else 0.0
            repeat_value = float(rng.normal(aov * 0.46, aov * 0.13)) if repeat else 0.0
            days_to_repeat = int(np.clip(rng.normal(48, 18), 7, 90)) if repeat else np.nan
            rows.append({
                "session_id": sid, "cohort_month": str(month), "channel": ch,
                "is_lead": int(lead), "is_consult": int(consult),
                "is_buyer": int(buyer), "repeat_90d": int(repeat),
                "first_order_inr": round(max(first_value, 0), 2),
                "repeat_order_inr": round(max(repeat_value, 0), 2),
                "days_to_repeat": days_to_repeat,
                "cac_inr_per_session_proxy": cac / max(lead_r * consult_r * buy_r, 0.001) / 12,
            })
df = pd.DataFrame(rows)
df["revenue_90d_inr"] = df["first_order_inr"] + df["repeat_order_inr"]

# --- SQL-style aggregation: funnel by channel (GROUP BY channel) ---
funnel = df.groupby("channel").agg(
    sessions=("session_id", "count"), leads=("is_lead", "sum"),
    consults=("is_consult", "sum"), buyers=("is_buyer", "sum"),
    repeat_buyers=("repeat_90d", "sum"),
    revenue_90d_inr=("revenue_90d_inr", "sum"),
).reset_index()
funnel["lead_rate_pct"] = 100 * funnel.leads / funnel.sessions
funnel["consult_rate_of_leads_pct"] = 100 * funnel.consults / funnel.leads
funnel["buy_rate_of_consults_pct"] = 100 * funnel.buyers / funnel.consults
funnel["session_to_buyer_pct"] = 100 * funnel.buyers / funnel.sessions
funnel["repeat_90d_rate_pct"] = 100 * funnel.repeat_buyers / funnel.buyers
funnel["revenue_per_session_inr"] = funnel.revenue_90d_inr / funnel.sessions
funnel["revenue_per_buyer_90d_inr"] = funnel.revenue_90d_inr / funnel.buyers
funnel = funnel.sort_values("revenue_per_session_inr", ascending=False).round(2)

# --- Cohort view: repeat quality by acquisition month (buyers only) ---
buyers = df[df.is_buyer == 1]
cohort = buyers.groupby("cohort_month").agg(
    buyers=("session_id", "count"), repeat_buyers=("repeat_90d", "sum"),
    first_revenue_inr=("first_order_inr", "sum"),
    revenue_90d_inr=("revenue_90d_inr", "sum"),
    median_days_to_repeat=("days_to_repeat", "median"),
).reset_index()
cohort["repeat_90d_rate_pct"] = 100 * cohort.repeat_buyers / cohort.buyers
cohort["repeat_revenue_share_pct"] = 100 * (cohort.revenue_90d_inr - cohort.first_revenue_inr) / cohort.revenue_90d_inr
cohort = cohort.round(2)

# Channel x cohort repeat matrix, the classic cohort heatmap table for an ops dashboard.
matrix = (buyers.pivot_table(index="cohort_month", columns="channel",
          values="repeat_90d", aggfunc="mean") * 100).round(1)

funnel.to_csv(OUT / "funnel_by_channel.csv", index=False)
cohort.to_csv(OUT / "cohort_repeat_summary.csv", index=False)
matrix.to_csv(OUT / "cohort_channel_repeat_matrix_pct.csv")
df.to_csv(OUT / "simulated_sessions.csv", index=False)

# --- Findings, computed from the tables above, never hard-coded ---
best = funnel.iloc[0]; worst = funnel.iloc[-1]
vet = funnel[funnel.channel == "Vet Referral"].iloc[0]
insta = funnel[funnel.channel == "Instagram"].iloc[0]
partner = funnel[funnel.channel.isin(["Vet Referral", "Shelter Partner"])]
partner_buyers = partner.buyers.sum(); partner_repeat = partner.repeat_buyers.sum()
partner_rev_share = 100 * partner.revenue_90d_inr.sum() / funnel.revenue_90d_inr.sum()
partner_session_share = 100 * partner.sessions.sum() / funnel.sessions.sum()
first_c, last_c = cohort.iloc[0], cohort.iloc[-1]
# What if Instagram repeat matched the partner repeat rate? Sensitivity, not a forecast.
partner_repeat_rate = partner_repeat / partner_buyers
insta_gap_buyers = max(partner_repeat_rate - insta.repeat_90d_rate_pct / 100, 0) * insta.buyers
avg_repeat_value = buyers.loc[buyers.repeat_90d == 1, "repeat_order_inr"].mean()
upside_inr = insta_gap_buyers * avg_repeat_value

findings = f"""# Findings: D2C Repeat-Purchase Cohort and Partner Funnel Analyser

All data are simulated with seed {SEED}. Numbers below are computed by analysis.py
from that simulated dataset. They illustrate method and decision logic only.
They are not Sidekick results.

## Headline findings

1. Partner-led demand is worth far more per session than paid social in this
simulation. {best.channel} produces Rs {best.revenue_per_session_inr:,.0f} of
90-day revenue per session versus Rs {worst.revenue_per_session_inr:,.0f} for
{worst.channel}, a {best.revenue_per_session_inr / worst.revenue_per_session_inr:.1f}x gap.
The gap is a funnel quality story, not a traffic story: vet referrals convert
at {vet.session_to_buyer_pct:.1f}% session to buyer and repeat at
{vet.repeat_90d_rate_pct:.1f}% within 90 days, versus {insta.session_to_buyer_pct:.1f}%
and {insta.repeat_90d_rate_pct:.1f}% for Instagram.

2. Vet and shelter partners supply only {partner_session_share:.1f}% of sessions
but {partner_rev_share:.1f}% of 90-day revenue. That concentration argues for
treating partner onboarding, fitting support, and follow-up as a growth lever
in its own right, with its own ops dashboard, rather than as a referral side
channel. The risk to watch is dependence: if partner quality slips, revenue
per session falls faster than session volume would suggest.

3. Cohort quality ends the simulated half year higher than it starts, but
noisily, which is itself a reporting lesson. Repeat within 90 days is
{first_c.repeat_90d_rate_pct:.1f}% for the {first_c.cohort_month} cohort and
{last_c.repeat_90d_rate_pct:.1f}% for {last_c.cohort_month}, with month to month
movement in between, so cohorts should be read as a trend with sample sizes
attached, never as a single month verdict. Repeat
orders contribute {last_c.repeat_revenue_share_pct:.1f}% of that cohort's 90-day
revenue. Median time to repeat is about {cohort.median_days_to_repeat.median():.0f} days,
so a day 30 to day 55 check-in window is where a reminder or accessory
recommendation would be tested first.

4. Sensitivity check: if Instagram buyers repeated at the combined partner
rate of {100 * partner_repeat_rate:.1f}% instead of {insta.repeat_90d_rate_pct:.1f}%,
that is roughly {insta_gap_buyers:.0f} extra repeat buyers and about
Rs {upside_inr:,.0f} of extra 90-day repeat revenue on the same simulated base,
before any extra spend. This frames the prize for better fitting guidance and
post-purchase follow-up for social-acquired buyers. It is a sensitivity, not
a forecast, because channel intent differs.

## What I would do next with real data

- Join this funnel to contribution margin by product so revenue per session
becomes margin per session, the unit economics view a founder actually needs.
- Split repeat purchase into consumables, accessories, and replacement parts,
because each has a different natural reorder clock.
- Track consult-to-buyer drop-off by reason code (price, fit uncertainty,
vet advice pending, delivery time) using SQL-style aggregation on reason
fields, then fix the largest reason first.
- Report cohorts weekly on an ops dashboard with a fixed 90-day maturity
rule, so immature cohorts are never compared with mature ones.

## Method in one line

Simulated sessions flow through lead, consult, first purchase, and 90-day
repeat stages by channel and cohort month; funnel analytics and cohort
aggregation then compare conversion, repeat purchase, and revenue per session.
"""
(OUT / "findings.md").write_text(findings)
print(funnel.to_string(index=False))
print(cohort.to_string(index=False))
print(f"Wrote outputs to {OUT}")
