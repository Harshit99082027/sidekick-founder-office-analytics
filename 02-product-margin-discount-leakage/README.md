# Product Margin and Discount Leakage Tracker for Pet Mobility SKUs

Built for a Founder's Office Intern application to Sidekick, a D2C dog
mobility startup. This project shows how I would protect unit economics on
a small, high-ticket SKU range where one wrong-size return or one
unapproved discount can erase the margin on several good orders.

## Simulated data, stated plainly

All data are simulated in `analysis.py` with fixed seed 7. Prices, COGS,
discounts, shipping, channel fees, and return rates for eight invented pet
mobility SKUs are assumptions, not Sidekick figures and not market
research. No real Sidekick data is used. The transferable part is the
tracker structure: contribution margin by product, channel, and discount
band, plus a leakage definition a founder can act on weekly.

## Method

- Simulated 6,000 orders across eight SKUs (wheelchairs in three sizes,
  harness, ramp, stroller, sling, replacement wheel kit) and four channels
  (D2C Website, Marketplace, Partner Clinic, WhatsApp Sale).
- Each order carries list price, discount, COGS, shipping, packaging,
  channel fee, and a return outcome. A returned order refunds sales and
  loses shipping, packaging, and part of COGS to refurbishment.
- Discount leakage is defined as discount given beyond the approved cap
  for that channel, reported in rupees. Caps in the simulation are 10%
  for D2C and WhatsApp, 15% for Marketplace and Partner Clinic.
- SQL-style aggregation produces margin by product, margin by channel,
  margin by discount band, and the loss-making order pockets for an
  ops dashboard.

## Key findings, with computed numbers

- Margin by product is led by accessories, not the hero device. Support
  Harness kept a 37.7% contribution margin after COGS, shipping,
  packaging, channel fees, and returns, while Pet Stroller kept 18.2%.
  The implication is bundling: attach a high-margin harness, sling, or
  wheel kit to every wheelchair sale instead of discounting the
  wheelchair itself.
- Discount leakage beyond approved caps totalled Rs 3,092,750 on
  Rs 61,322,541 of gross sales, 5.0% of gross. Enforcing caps even
  halfway would add roughly 10.8% to total contribution of
  Rs 14,299,826 if order volume held. Volume is the assumption to test,
  because some deep discounts may win orders that would otherwise be lost.
- Channel choice changed unit economics more than headline price. D2C
  Website orders averaged 11.0% discount and kept a 36.9% contribution
  margin. Marketplace orders averaged 21.2% discount, returned more often
  (7.6% versus 5.7%), and kept only 16.4%. A marketplace can still be
  right for discovery, but it should be judged on margin and repeat
  purchase, not gross merchandise value.
- Orders at 20% discount or more kept an 18.4% contribution margin
  versus 39.6% for orders at 10% or less, and 6.9% of all simulated
  orders lost money after shipping and returns. The largest loss pocket
  was Dog Wheelchair M on D2C Website with 35 loss-making orders, the
  exact cell a weekly dashboard should flag.

Full computed findings are in `outputs/findings.md`.

## Outputs

- `outputs/margin_by_product.csv`: orders, sales, contribution, leakage,
  return rate, and margin by product.
- `outputs/margin_by_channel.csv`: the same view by sales channel.
- `outputs/margin_by_discount_band.csv`: margin and returns by discount
  depth, which is where discount policy gets set.
- `outputs/loss_making_orders_by_channel_sku.csv`: where loss-making
  orders concentrate.
- `outputs/simulated_orders.csv`: the simulated order-level dataset.
- `outputs/findings.md`: findings generated from the computed tables.

## How I would explain it in an interview

"Everything here is simulated with a fixed seed, because the point is to
show how I would run the margin conversation, not to claim knowledge of
Sidekick's costs. I built contribution margin properly, after shipping,
channel fees, and returns, because a mobility device is heavy and
size-sensitive, so gross margin alone flatters every SKU. Then I defined
discount leakage as discount beyond the approved channel cap and priced
it in rupees, because a founder can act on rupees this week. In the
simulation, accessories carry the margin, marketplace orders keep less
than half the D2C margin rate, and leakage is large enough that cap
enforcement beats a price rise as the first lever, provided volume holds.
With real data I would reconcile shipping and fees to courier and gateway
invoices monthly, add return reason codes, and report leakage by product
and channel on the same ops dashboard as the sales funnel."

## Run it

```bash
python3 analysis.py
```

Requires Python 3 with pandas and numpy. Outputs regenerate in `outputs/`
and are identical on every run because the seed is fixed.
