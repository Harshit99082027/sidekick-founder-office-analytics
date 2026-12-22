# Findings: Product Margin and Discount Leakage Tracker for Pet Mobility SKUs

All data are simulated with seed 7. Prices, costs, discounts, and return
rates are invented assumptions. Numbers below are computed by analysis.py and
show method and decision logic only. They are not Sidekick results.

## Headline findings

1. Margin by product is led by accessories, not the hero device.
Support Harness earns a 37.7% contribution margin
after COGS, shipping, packaging, channel fees, and returns, while
Pet Stroller earns 18.2%. The commercial
implication is bundling: attach a high-margin harness, sling, or wheel kit to
every wheelchair sale instead of discounting the wheelchair itself.

2. Discount leakage, defined as discount given beyond the approved channel
cap, totals Rs 3,092,750 on Rs 61,322,541 of gross sales
(5.0% of gross). Enforcing caps even halfway
would add roughly 10.8% to total contribution of
Rs 14,299,826 in this simulation if order volume held. Volume is
the assumption to test, because some deep discounts may be winning orders
that would otherwise be lost.
That makes cap enforcement and approval rules the cheapest margin lever
available, ahead of price rises.

3. Channel choice changes unit economics more than headline price does.
D2C Website orders average 11.0% discount and keep a
36.9% contribution margin. Marketplace orders
average 21.2% discount, pay higher channel fees, return
more often (7.6% versus 5.7%), and keep
only 16.4%. Marketplace may still be right for
discovery, but it should be judged on margin and repeat purchase, not gross
merchandise value.

4. Deep discounting destroys the order, it does not just trim it. Orders at
20% discount or more keep a 18.4% contribution margin versus
39.6% for orders at 10% or less, and 6.9% of all
simulated orders lose money after shipping and returns. The single largest
loss pocket is Dog Wheelchair M on D2C Website with
35 loss-making orders, which is exactly the cell an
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
