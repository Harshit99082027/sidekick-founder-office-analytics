# Findings: Vet and Shelter Partner Performance Scorecard

All data are simulated with seed 11. Partner counts, referrals, conversion,
and revenue are invented assumptions. Numbers below are computed by
analysis.py and show method and decision logic only. They are not Sidekick
results and no real partner is described.

## Headline findings

1. Partner revenue is concentrated, which is both the opportunity and the
risk. The top 10 of 64 simulated partners generate 28.8% of
partner revenue, and 3 partners reach the Champion tier
(score 78 or above). A founder should know those names, protect those
relationships personally, and copy their onboarding and fitting routine to
the rest of the network.

2. Partner type matters through conversion quality, not just referral volume.
Rehab Centre partners produce Rs 8,950
per referral at 59.2% conversion, versus
Rs 3,948 and 43.1% for
Animal Shelter partners. Recruitment should therefore weight
expected conversion and repeat purchase, not footfall alone, and commission
should reward a converted, retained buyer rather than a raw referral.

3. Good partners are good on several dimensions at once. Across partners,
conversion and repeat rate move together (correlation 0.49 in this
simulation), which suggests the same underlying behaviour: careful case
selection, honest fit advice, and follow-up. That is why the scorecard
weights conversion at 28% and repeat purchase at 22% instead of ranking on
revenue alone, which would simply reward size.

4. The tail is fixable or removable. 21 partners sit in the Watch
tier and 12 are effectively dormant at 8 or fewer referrals in six
months. If Watch-tier partners converted at the median Strong-tier rate,
that alone is about 131 extra buyers and roughly
Rs 1,419,302 of revenue on the same referral base, assuming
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
