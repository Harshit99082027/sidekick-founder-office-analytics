# Findings: D2C Repeat-Purchase Cohort and Partner Funnel Analyser

All data are simulated with seed 42. Numbers below are computed by analysis.py
from that simulated dataset. They illustrate method and decision logic only.
They are not Sidekick results.

## Headline findings

1. Partner-led demand is worth far more per session than paid social in this
simulation. Vet Referral produces Rs 4,684 of
90-day revenue per session versus Rs 190 for
Instagram, a 24.6x gap.
The gap is a funnel quality story, not a traffic story: vet referrals convert
at 34.1% session to buyer and repeat at
49.8% within 90 days, versus 2.4%
and 22.6% for Instagram.

2. Vet and shelter partners supply only 18.3% of sessions
but 72.3% of 90-day revenue. That concentration argues for
treating partner onboarding, fitting support, and follow-up as a growth lever
in its own right, with its own ops dashboard, rather than as a referral side
channel. The risk to watch is dependence: if partner quality slips, revenue
per session falls faster than session volume would suggest.

3. Cohort quality ends the simulated half year higher than it starts, but
noisily, which is itself a reporting lesson. Repeat within 90 days is
36.9% for the 2025-01 cohort and
40.6% for 2025-06, with month to month
movement in between, so cohorts should be read as a trend with sample sizes
attached, never as a single month verdict. Repeat
orders contribute 15.9% of that cohort's 90-day
revenue. Median time to repeat is about 49 days,
so a day 30 to day 55 check-in window is where a reminder or accessory
recommendation would be tested first.

4. Sensitivity check: if Instagram buyers repeated at the combined partner
rate of 47.4% instead of 22.6%,
that is roughly 31 extra repeat buyers and about
Rs 142,724 of extra 90-day repeat revenue on the same simulated base,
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
