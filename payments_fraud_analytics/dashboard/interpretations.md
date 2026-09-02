# Dashboard Interpretations

## Headline
Total GMV is INR 382,603; captured success rate is 85.56%. The reconciliation match rate is 90.49%, reflecting rows that exist in both exports with identical amount and status, while the chargeback ratio is 5.12% on a count basis. The gap between operational success and reconciliation match quality highlights why payment operations need both transaction KPIs and control metrics.

## Trends
Daily GMV shows the platform's payment volume across the 30-day synthetic window, while chargeback counts identify days where loss events concentrate. Spikes should be investigated alongside merchant, user, and risk-score context rather than interpreted as causal on their own.

## Breakdown
UPI is expected to dominate transaction volume because the seed data assigns it the highest payment-method probability. Category GMV is more dependent on the seeded merchant mix and transaction amounts, making it useful for prioritising operational review by business vertical.

## Details
The detail table ranks merchants by transaction count and flags merchants above a 1% count-based chargeback ratio. This deliberately uses a low threshold so the dashboard surfaces operationally relevant merchants for review, while the small synthetic sample means flagged merchants should not be treated as proof of persistent real-world risk.
