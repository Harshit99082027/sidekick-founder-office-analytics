"""
Product Margin and Discount Leakage Tracker for Pet Mobility SKUs
SIMULATED DATA ONLY. No real Sidekick, product, price, or cost data is used.
Fixed seed for reproducibility. Run: python3 analysis.py
Outputs are written to ./outputs/
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 7
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(SEED)

# SKU assumptions: list price, unit COGS, base return rate, order weight.
# These are invented to exercise the tracker, not observed market prices.
skus = {
    "Dog Wheelchair S":      (12999, 6100, 0.06, 0.14),
    "Dog Wheelchair M":      (15999, 7600, 0.07, 0.18),
    "Dog Wheelchair L":      (18999, 9300, 0.09, 0.11),
    "Support Harness":       ( 3499, 1350, 0.05, 0.17),
    "Mobility Ramp":         ( 7999, 4100, 0.08, 0.10),
    "Pet Stroller":          (11999, 6800, 0.10, 0.08),
    "Lift Support Sling":    ( 2499,  980, 0.04, 0.12),
    "Replacement Wheel Kit": ( 1999,  720, 0.02, 0.10),
}
channels = {
    # order share, mean discount %, approved discount cap %, channel fee % of net sales
    "D2C Website":   (0.46,  9, 10, 0.02),
    "Marketplace":   (0.28, 19, 15, 0.14),
    "Partner Clinic":(0.18, 12, 15, 0.08),
    "WhatsApp Sale": (0.08, 16, 10, 0.01),
}
N = 6000
sku_names = list(skus); sku_w = np.array([skus[s][3] for s in sku_names]); sku_w /= sku_w.sum()
ch_names = list(channels); ch_w = np.array([channels[c][0] for c in ch_names]); ch_w /= ch_w.sum()

rows = []
for oid in range(1, N + 1):
    sku = rng.choice(sku_names, p=sku_w)
    ch = rng.choice(ch_names, p=ch_w)
    list_price, cogs, base_return, _ = skus[sku]
    _, mean_disc, cap, fee_rate = channels[ch]
    # Large-ticket SKUs get pushed harder on discount in this simulation.
    disc = float(np.clip(rng.normal(mean_disc + (4 if list_price > 11000 else 0), 6), 0, 42))
    qty = 1 if rng.random() < 0.92 else 2
    gross = list_price * qty
    net_sales = gross * (1 - disc / 100)
    # Shipping is mostly absorbed by the seller; heavier SKUs cost more to ship.
    shipping = float(np.clip(rng.normal(180 + list_price * 0.018, 70), 60, 900)) * qty
    packaging = 90 * qty
    channel_fee = net_sales * fee_rate
    # Returns rise with deep discounting (impulse buy, wrong size) in the simulation.
    return_prob = min(base_return + max(disc - 20, 0) * 0.006, 0.35)
    returned = rng.random() < return_prob
    # A returned order refunds net sales and loses shipping, packaging, and 25% of COGS to refurbishment.
    if returned:
        contribution = -shipping - packaging - 0.25 * cogs * qty
        realised_sales = 0.0
    else:
        contribution = net_sales - cogs * qty - shipping - packaging - channel_fee
        realised_sales = net_sales
    leakage = gross * max(disc - cap, 0) / 100  # discount given beyond the approved cap
    rows.append({
        "order_id": oid, "sku": sku, "channel": ch, "qty": qty,
        "list_price_inr": list_price, "discount_pct": round(disc, 2),
        "approved_cap_pct": cap, "gross_inr": gross,
        "net_sales_inr": round(realised_sales, 2),
        "cogs_inr": cogs * qty, "shipping_inr": round(shipping, 2),
        "channel_fee_inr": round(channel_fee, 2),
        "returned": int(returned),
        "contribution_inr": round(contribution, 2),
        "discount_leakage_inr": round(leakage, 2),
    })
df = pd.DataFrame(rows)
df["contribution_margin_pct"] = np.where(df.net_sales_inr > 0,
    100 * df.contribution_inr / df.net_sales_inr, np.nan)
df["discount_band"] = pd.cut(df.discount_pct, [-0.1, 5, 10, 15, 20, 30, 100],
    labels=["0-5%", "5-10%", "10-15%", "15-20%", "20-30%", "30%+"])

# --- SQL-style aggregation: margin by product (GROUP BY sku) ---
by_sku = df.groupby("sku").agg(
    orders=("order_id", "count"), gross_inr=("gross_inr", "sum"),
    net_sales_inr=("net_sales_inr", "sum"),
    contribution_inr=("contribution_inr", "sum"),
    leakage_inr=("discount_leakage_inr", "sum"),
    return_rate_pct=("returned", lambda s: 100 * s.mean()),
    avg_discount_pct=("discount_pct", "mean"),
).reset_index()
by_sku["contribution_margin_pct"] = 100 * by_sku.contribution_inr / by_sku.net_sales_inr
by_sku["leakage_pct_of_gross"] = 100 * by_sku.leakage_inr / by_sku.gross_inr
by_sku = by_sku.sort_values("contribution_margin_pct", ascending=False).round(2)

by_channel = df.groupby("channel").agg(
    orders=("order_id", "count"), gross_inr=("gross_inr", "sum"),
    net_sales_inr=("net_sales_inr", "sum"),
    contribution_inr=("contribution_inr", "sum"),
    leakage_inr=("discount_leakage_inr", "sum"),
    return_rate_pct=("returned", lambda s: 100 * s.mean()),
    avg_discount_pct=("discount_pct", "mean"),
).reset_index()
by_channel["contribution_margin_pct"] = 100 * by_channel.contribution_inr / by_channel.net_sales_inr
by_channel["leakage_pct_of_gross"] = 100 * by_channel.leakage_inr / by_channel.gross_inr
by_channel = by_channel.sort_values("contribution_margin_pct", ascending=False).round(2)

by_band = df.groupby("discount_band", observed=True).agg(
    orders=("order_id", "count"), net_sales_inr=("net_sales_inr", "sum"),
    contribution_inr=("contribution_inr", "sum"),
    return_rate_pct=("returned", lambda s: 100 * s.mean()),
).reset_index()
by_band["contribution_margin_pct"] = 100 * by_band.contribution_inr / by_band.net_sales_inr
by_band = by_band.round(2)

# Loss-making orders: where unit economics break at order level.
loss = df[df.contribution_inr < 0]
loss_by = loss.groupby(["channel", "sku"]).size().reset_index(name="loss_orders") \
    .sort_values("loss_orders", ascending=False)

by_sku.to_csv(OUT / "margin_by_product.csv", index=False)
by_channel.to_csv(OUT / "margin_by_channel.csv", index=False)
by_band.to_csv(OUT / "margin_by_discount_band.csv", index=False)
loss_by.to_csv(OUT / "loss_making_orders_by_channel_sku.csv", index=False)
df.to_csv(OUT / "simulated_orders.csv", index=False)

# --- Findings from computed tables ---
best_sku, worst_sku = by_sku.iloc[0], by_sku.iloc[-1]
market = by_channel[by_channel.channel == "Marketplace"].iloc[0]
d2c = by_channel[by_channel.channel == "D2C Website"].iloc[0]
total_leak = df.discount_leakage_inr.sum(); total_gross = df.gross_inr.sum()
total_contrib = df.contribution_inr.sum()
deep = by_band[by_band.discount_band.astype(str).isin(["20-30%", "30%+"])]
deep_margin = 100 * deep.contribution_inr.sum() / deep.net_sales_inr.sum()
shallow = by_band[by_band.discount_band.astype(str).isin(["0-5%", "5-10%"])]
shallow_margin = 100 * shallow.contribution_inr.sum() / shallow.net_sales_inr.sum()
loss_share = 100 * len(loss) / len(df)
top_loss = loss_by.iloc[0]
# Halving leakage is a policy sensitivity: contribution uplift if caps were enforced halfway.
half_leak_uplift_pct = 100 * (0.5 * total_leak) / total_contrib

findings = f"""# Findings: Product Margin and Discount Leakage Tracker for Pet Mobility SKUs

All data are simulated with seed {SEED}. Prices, costs, discounts, and return
rates are invented assumptions. Numbers below are computed by analysis.py and
show method and decision logic only. They are not Sidekick results.

## Headline findings

1. Margin by product is led by accessories, not the hero device.
{best_sku.sku} earns a {best_sku.contribution_margin_pct:.1f}% contribution margin
after COGS, shipping, packaging, channel fees, and returns, while
{worst_sku.sku} earns {worst_sku.contribution_margin_pct:.1f}%. The commercial
implication is bundling: attach a high-margin harness, sling, or wheel kit to
every wheelchair sale instead of discounting the wheelchair itself.

2. Discount leakage, defined as discount given beyond the approved channel
cap, totals Rs {total_leak:,.0f} on Rs {total_gross:,.0f} of gross sales
({100 * total_leak / total_gross:.1f}% of gross). Enforcing caps even halfway
would add roughly {half_leak_uplift_pct:.1f}% to total contribution of
Rs {total_contrib:,.0f} in this simulation if order volume held. Volume is
the assumption to test, because some deep discounts may be winning orders
that would otherwise be lost.
That makes cap enforcement and approval rules the cheapest margin lever
available, ahead of price rises.

3. Channel choice changes unit economics more than headline price does.
D2C Website orders average {d2c.avg_discount_pct:.1f}% discount and keep a
{d2c.contribution_margin_pct:.1f}% contribution margin. Marketplace orders
average {market.avg_discount_pct:.1f}% discount, pay higher channel fees, return
more often ({market.return_rate_pct:.1f}% versus {d2c.return_rate_pct:.1f}%), and keep
only {market.contribution_margin_pct:.1f}%. Marketplace may still be right for
discovery, but it should be judged on margin and repeat purchase, not gross
merchandise value.

4. Deep discounting destroys the order, it does not just trim it. Orders at
20% discount or more keep a {deep_margin:.1f}% contribution margin versus
{shallow_margin:.1f}% for orders at 10% or less, and {loss_share:.1f}% of all
simulated orders lose money after shipping and returns. The single largest
loss pocket is {top_loss.sku} on {top_loss.channel} with
{int(top_loss.loss_orders)} loss-making orders, which is exactly the cell an
ops dashboard should flag weekly.

## What I would do next with real data

- Set discount caps by SKU and channel, with leakage reported weekly to the
founder as rupees, not just percent.
- Add size-fit return reason codes, because a wrong-size return on a
wheelchair costs far more than a discount point.
- Price bundles (device plus harness plus wheel kit) to protect margin by
product mix rather than headline discount.
- Reconcile this tracker monthly with payment gateway and courier invoices
so shipping and fees are actuals, not estimates.

## Method in one line

Simulated orders carry list price, discount, COGS, shipping, channel fee, and
returns; SQL-style aggregation then reports contribution margin by product,
channel, and discount band, plus leakage beyond approved caps.
"""
(OUT / "findings.md").write_text(findings)
print(by_sku.to_string(index=False))
print(by_channel.to_string(index=False))
print(by_band.to_string(index=False))
print(f"Wrote outputs to {OUT}")
