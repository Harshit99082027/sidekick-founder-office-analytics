"""
Vet and Shelter Partner Performance Scorecard
SIMULATED DATA ONLY. No real Sidekick, vet, shelter, or partner data is used.
Fixed seed for reproducibility. Run: python3 analysis.py
Outputs are written to ./outputs/
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 11
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(SEED)

# --- Simulate 64 partners over a 6-month window ---
partner_types = {
    # count, referrals mean, conversion mean, aov mean, repeat mean, return mean, days-to-close mean
    "Vet Clinic":    (34, 46, 0.52, 10800, 0.44, 0.05, 9),
    "Animal Shelter":(18, 38, 0.44,  9200, 0.38, 0.06, 13),
    "Rehab Centre":  (12, 30, 0.58, 12100, 0.51, 0.04, 7),
}
regions = ["Delhi NCR", "Mumbai", "Bengaluru", "Pune", "Hyderabad", "Chennai", "Kolkata", "Jaipur"]

rows = []
pid = 0
for ptype, (count, ref_m, conv_m, aov_m, rep_m, ret_m, days_m) in partner_types.items():
    for _ in range(count):
        pid += 1
        # A few dormant partners: onboarded but barely referring.
        dormant = rng.random() < 0.14
        referrals = int(max(rng.normal(4 if dormant else ref_m, 6 if dormant else ref_m * 0.45), 0))
        conv = float(np.clip(rng.normal(conv_m, 0.13), 0.05, 0.92))
        buyers = int(rng.binomial(referrals, conv)) if referrals else 0
        aov = float(np.clip(rng.normal(aov_m, 1800), 4500, 19000))
        repeat_rate = float(np.clip(rng.normal(rep_m, 0.12), 0.02, 0.9))
        repeat_buyers = int(rng.binomial(buyers, repeat_rate)) if buyers else 0
        return_rate = float(np.clip(rng.normal(ret_m, 0.025), 0.0, 0.25))
        returns = int(rng.binomial(buyers, return_rate)) if buyers else 0
        days = float(np.clip(rng.normal(days_m, 3.5), 2, 35))
        satisfaction = float(np.clip(rng.normal(4.35 + (conv - conv_m) * 0.8, 0.32), 2.8, 5.0))
        revenue = buyers * aov + repeat_buyers * aov * 0.46
        commission_rate = 0.08 if ptype == "Vet Clinic" else 0.05
        rows.append({
            "partner_id": f"P{pid:03d}", "partner_type": ptype,
            "region": rng.choice(regions),
            "months_active": int(rng.integers(2, 7)),
            "referrals": referrals, "buyers": buyers,
            "conversion_pct": round(100 * buyers / referrals, 2) if referrals else 0.0,
            "aov_inr": round(aov, 2), "repeat_buyers": repeat_buyers,
            "repeat_rate_pct": round(100 * repeat_buyers / buyers, 2) if buyers else 0.0,
            "returns": returns,
            "return_rate_pct": round(100 * returns / buyers, 2) if buyers else 0.0,
            "avg_days_to_close": round(days, 1),
            "satisfaction_5": round(satisfaction, 2),
            "revenue_inr": round(revenue, 2),
            "commission_inr": round(revenue * commission_rate, 2),
        })
df = pd.DataFrame(rows)
df["revenue_per_referral_inr"] = np.where(df.referrals > 0, df.revenue_inr / df.referrals, 0)
df["net_revenue_after_commission_inr"] = df.revenue_inr - df.commission_inr

# --- Scorecard: percentile ranks so unlike units can be combined honestly ---
# Weights reflect a founder priority order: conversion and repeat quality first,
# then revenue per referral, speed, satisfaction, and low returns.
weights = {
    "conversion_pct": 0.28, "repeat_rate_pct": 0.22,
    "revenue_per_referral_inr": 0.20, "satisfaction_5": 0.12,
    "avg_days_to_close": 0.10, "return_rate_pct": 0.08,  # last two are inverted
}
score = pd.Series(0.0, index=df.index)
for col, w in weights.items():
    pct = df[col].rank(pct=True) * 100
    if col in ("avg_days_to_close", "return_rate_pct"):
        pct = 100 - pct
    score += w * pct
df["scorecard_score"] = score.round(1)
df["tier"] = pd.cut(df.scorecard_score, [-1, 40, 60, 78, 101],
                    labels=["Watch", "Develop", "Strong", "Champion"])
df = df.sort_values("scorecard_score", ascending=False).reset_index(drop=True)

# --- SQL-style aggregation by partner type and region ---
by_type = df.groupby("partner_type").agg(
    partners=("partner_id", "count"), referrals=("referrals", "sum"),
    buyers=("buyers", "sum"), revenue_inr=("revenue_inr", "sum"),
    commission_inr=("commission_inr", "sum"),
    median_score=("scorecard_score", "median"),
).reset_index()
by_type["conversion_pct"] = 100 * by_type.buyers / by_type.referrals
by_type["revenue_per_referral_inr"] = by_type.revenue_inr / by_type.referrals
by_type["revenue_share_pct"] = 100 * by_type.revenue_inr / by_type.revenue_inr.sum()
by_type = by_type.sort_values("revenue_per_referral_inr", ascending=False).round(2)

by_region = df.groupby("region").agg(
    partners=("partner_id", "count"), referrals=("referrals", "sum"),
    buyers=("buyers", "sum"), revenue_inr=("revenue_inr", "sum"),
    median_score=("scorecard_score", "median"),
).reset_index()
by_region["conversion_pct"] = 100 * by_region.buyers / by_region.referrals
by_region["revenue_per_referral_inr"] = by_region.revenue_inr / by_region.referrals
by_region = by_region.sort_values("revenue_per_referral_inr", ascending=False).round(2)

df.to_csv(OUT / "partner_scorecard.csv", index=False)
by_type.to_csv(OUT / "partner_performance_by_type.csv", index=False)
by_region.to_csv(OUT / "partner_performance_by_region.csv", index=False)

# --- Findings from computed tables ---
top10 = df.head(10); bottom = df[df.tier == "Watch"]
champions = df[df.tier == "Champion"]
top10_share = 100 * top10.revenue_inr.sum() / df.revenue_inr.sum()
dormant = df[df.referrals <= 8]
best_type, worst_type = by_type.iloc[0], by_type.iloc[-1]
# Counterfactual: Watch-tier partners converting at the median Strong-tier rate.
strong_conv = df[df.tier == "Strong"].conversion_pct.median() / 100
watch_conv = bottom.buyers.sum() / max(bottom.referrals.sum(), 1)
extra_buyers = max(strong_conv - watch_conv, 0) * bottom.referrals.sum()
extra_revenue = extra_buyers * df.aov_inr.median()
corr = df[["conversion_pct", "repeat_rate_pct"]].corr().iloc[0, 1]

findings = f"""# Findings: Vet and Shelter Partner Performance Scorecard

All data are simulated with seed {SEED}. Partner counts, referrals, conversion,
and revenue are invented assumptions. Numbers below are computed by
analysis.py and show method and decision logic only. They are not Sidekick
results and no real partner is described.

## Headline findings

1. Partner revenue is concentrated, which is both the opportunity and the
risk. The top 10 of {len(df)} simulated partners generate {top10_share:.1f}% of
partner revenue, and {len(champions)} partners reach the Champion tier
(score 78 or above). A founder should know those names, protect those
relationships personally, and copy their onboarding and fitting routine to
the rest of the network.

2. Partner type matters through conversion quality, not just referral volume.
{best_type.partner_type} partners produce Rs {best_type.revenue_per_referral_inr:,.0f}
per referral at {best_type.conversion_pct:.1f}% conversion, versus
Rs {worst_type.revenue_per_referral_inr:,.0f} and {worst_type.conversion_pct:.1f}% for
{worst_type.partner_type} partners. Recruitment should therefore weight
expected conversion and repeat purchase, not footfall alone, and commission
should reward a converted, retained buyer rather than a raw referral.

3. Good partners are good on several dimensions at once. Across partners,
conversion and repeat rate move together (correlation {corr:.2f} in this
simulation), which suggests the same underlying behaviour: careful case
selection, honest fit advice, and follow-up. That is why the scorecard
weights conversion at 28% and repeat purchase at 22% instead of ranking on
revenue alone, which would simply reward size.

4. The tail is fixable or removable. {len(bottom)} partners sit in the Watch
tier and {len(dormant)} are effectively dormant at 8 or fewer referrals in six
months. If Watch-tier partners converted at the median Strong-tier rate,
that alone is about {extra_buyers:.0f} extra buyers and roughly
Rs {extra_revenue:,.0f} of revenue on the same referral base, assuming
referral volume and case mix stayed unchanged. That makes it an upper bound
for prioritisation, not a target. The practical
sequence is a 30-day reactivation sprint with a fitting kit and a named
contact, then exit or pause partners who still do not refer.

## How the scorecard works

Each partner is percentile-ranked on conversion, repeat rate, revenue per
referral, satisfaction, days to close (inverted), and return rate
(inverted), then combined with fixed weights into a 0 to 100 score and a
tier: Champion, Strong, Develop, or Watch. Percentiles stop one large
partner from dominating every metric, and fixed weights make the ranking
explainable to a partner in one conversation. The same table feeds an ops
dashboard for weekly partner performance reviews.

## What I would do next with real data

- Add case-mix adjustment, because a shelter handling severe mobility cases
should not be judged against a clinic seeing mild cases.
- Track time from referral to fitting, not just to purchase, since delay is
where referred families drop out.
- Link partner score to margin by product and repeat purchase so a partner
who sells discounted, return-prone orders is not over-rewarded.
- Review tiers monthly with SQL-style aggregation by partner type and
region, and log the action taken for every Watch partner.

## Method in one line

Simulated vet, shelter, and rehab partners are scored on weighted percentile
ranks for conversion, repeat purchase, revenue per referral, satisfaction,
speed, and returns, then tiered for action.
"""
(OUT / "findings.md").write_text(findings)
print(by_type.to_string(index=False))
print(df.head(10)[["partner_id", "partner_type", "region", "scorecard_score", "tier"]].to_string(index=False))
print(f"Wrote outputs to {OUT}")
