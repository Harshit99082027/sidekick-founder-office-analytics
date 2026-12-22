# Vet and Shelter Partner Performance Scorecard

Built for a Founder's Office Intern application to Sidekick, a D2C dog
mobility startup. If vets, shelters, and rehab centres are where trusted
demand comes from, then partner performance needs the same rigour as paid
marketing. This project shows the scorecard I would run.

## Simulated data, stated plainly

All data are simulated in `analysis.py` with fixed seed 11. The 64
partners, their referrals, conversion, revenue, and satisfaction scores
are invented; no real Sidekick partner is described and no number here is
a Sidekick result. The transferable part is the scoring design: weighted
percentile ranks, explainable tiers, and an action for every tier.

## Method

- Simulated 34 vet clinics, 18 animal shelters, and 12 rehab centres
  across eight regions over a six-month window, including a dormant tail
  of partners who were onboarded but barely refer.
- Each partner is percentile-ranked on conversion (28% weight), repeat
  purchase rate (22%), revenue per referral (20%), satisfaction (12%),
  days to close inverted (10%), and return rate inverted (8%).
- Percentiles stop one large partner from dominating every metric, and
  fixed weights make the score explainable to a partner in one
  conversation. Scores map to tiers: Champion, Strong, Develop, Watch.
- SQL-style aggregation summarises partner performance by type and by
  region for the weekly ops dashboard.

## Key findings, with computed numbers

- Partner revenue is concentrated. The top 10 of 64 simulated partners
  generated 28.8% of partner revenue, and only 3 reached the Champion
  tier. Those relationships should be protected personally, and their
  onboarding and fitting routine copied to the rest of the network. The
  concentration is also a dependence risk worth naming.
- Partner type matters through conversion quality, not referral volume.
  Rehab centres produced Rs 8,950 per referral at 59.2% conversion,
  versus Rs 3,948 and 43.1% for animal shelters. Recruitment should
  weight expected conversion and repeat purchase over footfall, and
  commission should reward a converted, retained buyer rather than a
  raw referral.
- Conversion and repeat rate moved together across partners (correlation
  0.49), which suggests one underlying behaviour: careful case
  selection, honest fit advice, and follow-up. That is why the scorecard
  weights quality metrics above raw revenue, which would simply reward
  size.
- The tail is fixable or removable. 21 partners sat in the Watch tier
  and 12 were effectively dormant at 8 or fewer referrals in six months.
  If Watch partners converted at the median Strong-tier rate, that is
  about 131 extra buyers and roughly Rs 1,419,302 of revenue on the same
  referral base, assuming volume and case mix held. That is an upper
  bound for prioritisation, not a target. The practical sequence is a
  30-day reactivation sprint, then pause partners who still do not refer.

Full computed findings are in `outputs/findings.md`.

## Outputs

- `outputs/partner_scorecard.csv`: every partner with referrals,
  conversion, repeat rate, returns, revenue, score, and tier.
- `outputs/partner_performance_by_type.csv`: vet clinic, shelter, and
  rehab centre comparison.
- `outputs/partner_performance_by_region.csv`: the same view by region.
- `outputs/findings.md`: findings generated from the computed tables.

## How I would explain it in an interview

"The partners and numbers are simulated, and I would say so upfront. The
design choices are what I want to defend. First, I rank partners on
percentiles rather than raw values, so a big clinic does not win every
metric by size alone. Second, I weight conversion and repeat purchase
above revenue, because in the simulation they move together and both
reflect advice quality, which is what a mobility brand is really buying
from a partner. Third, every tier has an action: protect Champions, copy
their routine, develop the middle, and reactivate or exit the Watch tail
within 30 days. With real data, the first refinement I would add is
case-mix adjustment, so a shelter handling severe cases is not judged
against a clinic seeing mild ones, and I would link the score to margin
by product so discounted, return-prone orders are not over-rewarded."

## Run it

```bash
python3 analysis.py
```

Requires Python 3 with pandas and numpy. Outputs regenerate in `outputs/`
and are identical on every run because the seed is fixed.
