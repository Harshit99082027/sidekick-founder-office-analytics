# D2C Repeat-Purchase Cohort and Partner Funnel Analyser

Built for a Founder's Office Intern application to Sidekick, a D2C dog
mobility startup. This project shows how I would analyse acquisition quality
for a considered, trust-led pet product where a vet or shelter recommendation
can matter more than an ad click.

## Simulated data, stated plainly

All data are simulated in `analysis.py` with fixed seed 42. No real Sidekick,
customer, or partner data is used, and none of the numbers below are Sidekick
results. Channel conversion rates, order values, and repeat rates are
assumptions I chose so the method could be tested end to end. The value of
the project is the funnel analytics structure, the cohort definitions, and
the decision logic, all of which transfer directly to real data.

## Method

- Simulated sessions for January to June 2025 cohorts across five channels:
  Instagram, Google Search, Vet Referral, Shelter Partner, and Marketplace.
- Each session flows through lead, consult, first purchase, and repeat
  purchase within 90 days, so drop-off is visible at every stage rather than
  only at checkout.
- SQL-style aggregation (group by channel, group by cohort month) produces
  the funnel table, the cohort repeat summary, and a channel by cohort
  repeat matrix of the kind that belongs on a weekly ops dashboard.
- A sensitivity check sizes the repeat purchase gap between social-acquired
  and partner-acquired buyers without pretending it is a forecast.

## Key findings, with computed numbers

- Vet Referral produced Rs 4,684 of 90-day revenue per session versus
  Rs 190 for Instagram, a 24.6x gap. Vet referrals converted at 34.1%
  session to buyer and repeated at 49.8% within 90 days, versus 2.4% and
  22.6% for Instagram. This is a funnel quality story, not a traffic story.
- Vet and shelter partners supplied only 18.3% of sessions but 72.3% of
  90-day revenue in the simulation. Partner onboarding and fitting support
  deserve treatment as a growth lever with its own ops dashboard, and the
  concentration is also a dependence risk to monitor.
- Cohort repeat quality ended higher than it started (36.9% for the
  2025-01 cohort, 40.6% for 2025-06) but moved noisily in between, so
  cohorts must be read as a trend with sample sizes attached. Median time
  to repeat was about 49 days, which points to a day 30 to day 55
  check-in window for testing reminders and accessory recommendations.
- If Instagram buyers repeated at the combined partner rate of 47.4%
  instead of 22.6%, that is roughly 31 extra repeat buyers and about
  Rs 142,724 of extra 90-day repeat revenue on the same simulated base.
  Channel intent differs, so this sizes the prize for better
  post-purchase follow-up; it does not promise it.

Full computed findings are in `outputs/findings.md`.

## Outputs

- `outputs/funnel_by_channel.csv`: sessions, leads, consults, buyers,
  repeat buyers, conversion at each stage, revenue per session.
- `outputs/cohort_repeat_summary.csv`: buyers, repeat rate, repeat
  revenue share, and median days to repeat by cohort month.
- `outputs/cohort_channel_repeat_matrix_pct.csv`: repeat rate by cohort
  and channel, the cohort heatmap table.
- `outputs/simulated_sessions.csv`: the simulated session-level dataset.
- `outputs/findings.md`: findings generated from the computed tables.

## How I would explain it in an interview

"I built this on simulated data because I do not have Sidekick's numbers,
and I would rather show honest method than invented results. The question
I wanted to answer is where a rupee of effort earns the most: more traffic,
or better partner-led demand. So I modelled the full funnel from session
to consult to first purchase to 90-day repeat, split by channel and by
monthly cohort. In the simulation, partner channels look small on sessions
but dominate revenue because they convert and repeat at far higher rates,
which tells me the first real dashboard I would build is revenue and
margin per session by channel, with cohorts reported only once they are
mature enough to compare. The first thing I would replace with real data
is my assumed conversion rates, and the first join I would add is
contribution margin, so revenue per session becomes margin per session,
the unit economics view the founder actually decides on."

## Run it

```bash
python3 analysis.py
```

Requires Python 3 with pandas and numpy. Outputs regenerate in `outputs/`
and are identical on every run because the seed is fixed.
