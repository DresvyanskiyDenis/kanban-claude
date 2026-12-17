See also: `metrics-telegram-bot.md` for the Telegram bot variant of these five metrics.
# Metrics: the five numbers tracked for every project

This guideline fixes which metrics the marketer tracks for each marketed project, how each is calculated, and how marketing work is judged against them. Use it when setting up tracking for a project, filling in `<worktree>/metrics.md`, or evaluating a campaign or video.

Source: Telegram post "Главные метрики SAAS продукта", https://t.me/your_pet_project/788, fetched 2026-11-13. Where the post is loose, the definitions below are tightened and marked "(tightened)". Thresholds attributed to the post are its numbers. No outside benchmarks are added.

## The five metrics

All money is revenue excluding tax/VAT, net of refunds and chargebacks, in one currency per project. All periods are calendar months unless stated.

### 1. Revenue retention
- **Post:** how much the same customers who paid last month brought this month. Below 50% is bad: the base is melting and each new customer only plugs a hole in the bucket.
- **Definition (tightened):** monthly net revenue retention on a cohort basis. Cohort = customers who paid in month M-1. `retention(M) = revenue in M from that cohort / revenue in M-1 from that cohort`. Customers first paying in M are excluded. Upgrades count, so the value can exceed 100%.
- **Inputs:** per-customer payments by month, from the payment provider (Stripe or similar).
- **Notes:** an annual plan pays once a year, so spread it as 1/12 per month or the month looks like churn. Below 50% (post): fix the product before buying more traffic.

### 2. Conversion to paid
- **Post:** of those who saw the product, how many paid. Above 5% is top, 3-5% is fine, below 3% keep working.
- **Definition (tightened):** the post's phrase "saw the product" is read as unique visitors to the product's landing page or app entry. `conversion(M) = new paying customers in M / unique visitors in M`. The post's thresholds apply only to this visitor-based number.
- **Diagnostics, not compared to thresholds:** sign-up to paid and trial start to paid. They have different denominators, so the post's 3% and 5% do not apply to them.
- **Inputs:** unique visitors (web analytics), new paying customers (payment provider). Payers in M may have first visited earlier; at low volume read the raw counts, not the percentage.

### 3. CAC
- **Post:** the whole ad budget for the month divided by new payers in the same month: the cost of acquiring one paying customer.
- **Definition (tightened):** `CAC(M) = ad spend in M / new paying customers in M`, using all new payers, organic included, so it is a blended figure. Ad spend only; tools and own time are excluded. With zero new payers CAC is undefined: write "n/a", never 0.
- **Inputs:** spend from the ad platforms (invoices or dashboards), new payers from the payment provider. "New" means first-ever payment in M.

### 4. LTV 30d
- **Post:** the average a paying customer brings in the first 30 days; CAC is paid back out of it.
- **Definition (tightened):** `LTV30 = total revenue in the 30 days starting at each customer's first payment, summed over the customers whose first payment fell in month M, divided by their number`. First payment included, refunds subtracted.
- **Inputs:** payment-level data from the payment provider.
- **Notes:** a month's value is final only 30 days after the month ends; fill the row then. It is revenue, not margin. If a customer's usage has real cost (for example AI API calls), note the margin next to it.

### 5. DAU / WAU / MAU
- **Post:** people who open the product per day, week, month. The closer DAU is to MAU, the more they pay. If it is needed once a month, they pay for a month and cancel.
- **Definition (tightened):** unique logged-in users with at least one active event, counted per day, per rolling 7 days and per month. Define the active event per project (the core action, not a page load) and write it in the project's `metrics.md`. Report DAU as the average of daily counts in the month. Stickiness = DAU/MAU.
- **Inputs:** product analytics events with a user id.
- **Reading:** the post gives no threshold and offers the DAU-to-MAU link as an observation, not a tested rule. Use it as a flag: low DAU/MAU together with low revenue retention points to a once-a-month product, a pricing or packaging problem rather than a traffic problem.

## How the five connect

- **Payback check:** `LTV30 >= CAC`. The ratio LTV30/CAC is recorded each month. At 1 or above, a customer pays back their acquisition cost within 30 days and spend may be scaled. Below 1, payback takes longer than 30 days: do not raise spend until conversion, price or CAC improves.
- Retention (1) says whether revenue lasts. Conversion (2) and CAC (3) say what traffic costs. LTV30 (4) says what a customer returns. DAU/WAU/MAU (5) is the early signal of whether they will keep paying.
- Conversion and CAC move together: for the same spend, higher conversion means lower CAC.

## What this repo does not optimise for

The post calls likes and sign-ups vanity: they feed the ego, the five metrics feed the business. So here:
- A campaign, video or post is judged by its effect on paid conversion and CAC, measured against the month before.
- Reach, views, likes and sign-ups are diagnostics only: they help explain a change in the five metrics and are never a goal.
- Every campaign gets a tracking tag (UTM or promo code) so its payers can be counted. If its payers cannot be counted, say so; do not substitute views.

## Before there is revenue or data

| Metric | Free or pre-launch project |
|---|---|
| DAU/WAU/MAU | Measurable from day one with analytics events |
| Conversion to paid | Not measurable. Visitor to sign-up rate may be tracked as a proxy and labelled so |
| CAC | Not measurable until the first payer. Record spend from the start |
| LTV 30d, revenue retention | Not measurable until payers exist and 30 days / one full month have passed |

Minimum tracking to set up first, before any spend:
1. Payment provider connected, with test mode used until the pre-payment audit passes (see `pre-payment-checklist.md`).
2. Product analytics with a user id and one defined active event.
3. Unique-visitor counting on the landing page.
4. A spend log: one line per month per ad platform.
5. Campaign tags on every link posted anywhere.

## Per-project record

Each project keeps `<worktree>/metrics.md`, one row per month, filled once the month's data is complete. Template:

```markdown
# <projectName>: metrics
Active event: <the single action that counts as "active">
Currency: <e.g. EUR>. Revenue excludes tax, net of refunds.

| Month | Ad spend | Visitors | New paying | Revenue retention | Conversion to paid | CAC | LTV 30d | DAU / WAU / MAU | LTV30 / CAC |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11 | 0 | 0 | 0 | n/a | n/a | n/a | n/a | 0 / 0 / 0 | n/a |

Notes: <what changed this month: campaign, price, release; what the numbers say>
```

Raw inputs are Ad spend, Visitors and New paying; the rest are computed from them and the payment and analytics exports. Write "n/a" where a metric is undefined, never 0.
