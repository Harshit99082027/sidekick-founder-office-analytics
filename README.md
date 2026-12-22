# Sidekick Founder's Office Intern: Analysis Projects

Three analysis projects built for Harsh's application to Sidekick, a D2C
dog mobility startup (Gurugram and remote), for a Founder's Office Intern
role. Together they cover the three questions a small D2C founder asks
every week: where does good demand come from, where does margin leak, and
which partners actually perform.

## Simulated data, stated plainly

Every dataset here is simulated in Python with a fixed seed. No real
Sidekick, customer, product, or partner data is used, and no number in
these projects is a Sidekick result. Assumptions are stated in each
script and README. The projects demonstrate method: funnel analytics,
cohorts and repeat purchase, unit economics and margin by product,
partner performance scoring, SQL-style aggregation, and the ops dashboards
these tables would feed.

## The projects

### 1. D2C Repeat-Purchase Cohort and Partner Funnel Analyser

Folder: `01-repeat-purchase-cohort-partner-funnel/`

Simulated sessions flow through lead, consult, first purchase, and 90-day
repeat purchase by channel and monthly cohort. Headline result: vet
referrals produced Rs 4,684 of 90-day revenue per session versus Rs 190
for Instagram, and partner channels supplied 18.3% of sessions but 72.3%
of 90-day revenue. The decision it supports: treat partner-led demand as
a growth lever, and judge channels on revenue and margin per session.

### 2. Product Margin and Discount Leakage Tracker for Pet Mobility SKUs

Folder: `02-product-margin-discount-leakage/`

Simulated orders for eight pet mobility SKUs across four channels, with
contribution margin after COGS, shipping, channel fees, and returns.
Headline result: accessories led margin by product (Support Harness
37.7% versus Pet Stroller 18.2%), discount leakage beyond approved caps
reached 5.0% of gross sales, and marketplace orders kept a 16.4%
contribution margin versus 36.9% on D2C. The decision it supports:
enforce discount caps, bundle accessories, and judge channels on margin.

### 3. Vet and Shelter Partner Performance Scorecard

Folder: `03-vet-shelter-partner-scorecard/`

Simulated vet clinics, shelters, and rehab centres scored on weighted
percentile ranks for conversion, repeat purchase, revenue per referral,
satisfaction, speed, and returns. Headline result: the top 10 of 64
partners generated 28.8% of partner revenue, rehab centres earned
Rs 8,950 per referral versus Rs 3,948 for shelters, and 21 partners sat
in the Watch tier. The decision it supports: protect top partners, copy
their routine, and reactivate or exit the tail.

## How the three fit together

Project 1 finds where quality demand comes from. Project 3 manages the
partners who supply it. Project 2 makes sure the resulting orders keep
their margin. With real data, the three tables join into one weekly
founder view: funnel and cohorts by channel, partner performance by tier,
and margin by product with leakage in rupees.

## Structure

Each project folder contains `analysis.py`, a `README.md` with method,
key findings, and an interview explanation, and an `outputs/` folder with
CSV summaries and a generated `findings.md`. Run any project with:

```bash
python3 analysis.py
```

Requires Python 3 with pandas and numpy. Fixed seeds make every output
reproducible.
