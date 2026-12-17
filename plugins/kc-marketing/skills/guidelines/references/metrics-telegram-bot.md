# Metrics for a Telegram bot: the five numbers, adapted

The bot variant of `metrics.md`: same five metrics, same strictness (net of refunds, cohort-based, "n/a" never 0), but the unit is a Telegram user who pressed Start, not a web visitor, and money arrives in Telegram Stars. Everything in `metrics.md` that is not changed here still applies.

Sources, fetched 2026-11-14: Bot API (core.telegram.org/bots/api), Bot features (core.telegram.org/bots/features), Bot Developer Terms (telegram.org/tos/bot-developers), Stars API (core.telegram.org/api/stars), Ad guidelines (ads.telegram.org/guidelines). Anything marked "unconfirmed" could not be verified there. Rules not from the post or from Telegram are marked "(rule here)".

## Funnel and denominators

One cohort = users who first pressed Start in month M, grouped by first-touch source (see Attribution). Every stage counts a person once. Stage rate = users at the stage / users at the previous stage, same cohort. Rates with a denominator under 10 are shown as raw counts (rule here, same spirit as `metrics.md`).

| # | Stage | Counted as | Rate denominator |
|---|---|---|---|
| 1 | Impression / post view | platform-reported views, not unique people | none (reach, diagnostic) |
| 2 | Click | platform-reported clicks | impressions (CTR) |
| 3 | `/start` | unique Telegram users, first-ever `/start`, own database | clicks (indicative only: platform clicks are not unique people) |
| 4 | Consent accepted | `consent_at` set | starts |
| 5 | Profile confirmed, trial starts | `trial_started_at` set | consent accepted |
| 6 | First digest delivered | first delivered digest | profile confirmed |
| 7 | Active in week 1 | at least one user action in the 7 days after first delivery | first digest delivered |
| 8 | Paid | first payment not refunded within the refund window | all starts (the conversion), and profile confirmed (diagnostic) |
| 9 | Renewed | second charge of the subscription | paid |

Chain: impression > click > /start > consent > profile confirmed > first digest > active week 1 > paid > renewed.

### Which thresholds carry over from `metrics.md`
- **Conversion to paid** = new payers from the start cohort / starts of that cohort. The post's 3% and 5% do **not** carry over: they are for "saw the product" visitors, and a start is a person who already clicked, opened Telegram and pressed Start, so a start-based rate is structurally higher. Telegram gives no unique visitor count to restore the post's denominator. Until the bot has its own history there is no threshold: compare against the previous month and label the number "start-based".
- **Revenue retention below 50% is bad** carries over unchanged (cohort revenue in Stars; see Retention).
- **LTV30 / CAC >= 1 before raising spend** carries over unchanged.
- **DAU/MAU** has no threshold in the post; none is added.
- Lag: with a trial, a payer appears at least trial-length days after Start, and net of refunds only after the refund window. A start cohort is final `trial + refund window` days after the month ends (for example 7 + 7); fill its conversion, CAC and LTV30 then. The calendar-month `new payers in M / starts in M` is allowed as a quick read and is labelled "calendar".

## Attribution

- **Link:** one deep link per placement, `https://t.me/<bot>?start=<payload>`; the bot then receives `/start <payload>`. Bot features page: "A-Z, a-z, 0-9, _ and - are allowed." and "The parameter can be up to 64 characters long." It recommends base64url for binary content; labels need no encoding. Telegram Ads allows it: "If the destination is a Telegram bot, links may include start parameters for the bot."
- **Format (rule here):** `src_<label>`, label lowercase `a-z0-9-`, at most 32 characters, one label per placement (`src_tgads-channel-01`). The bot accepts only labels from an allowlist and logs the truncated rest as unknown. Keep a table label > placement, creative, date, cost in `<worktree>/sources.md`; a label is never reused for another placement.
- **First touch wins.** The first payload seen for a Telegram user id is stored once and never overwritten. A user who returns through another link is a re-touch: logged as an event, not counted as a new start.
- **No payload, or not allowlisted:** source = `none`. Reported as its own row ("untagged"), never merged into a placement. Blended CAC (below) still counts these users.
- **Already a user:** `/start` from an existing user changes nothing in attribution. A deleted account that returns is a new start but keeps its original source if the row survives (rule here: decide and write it in `metrics.md`).
- **The start must be recorded before consent.** The payload arrives in the `/start` message; a user may accept consent minutes later or never. Store it at `/start` time or carry it into the consent step, otherwise stage 3 and the payload are lost for everyone who drops there.
- **Invite links are not start parameters.** `createChatInviteLink` links (name 0-32 characters, `member_limit`) join people to a chat or channel and never reach a bot. Use them only if a channel sits in front of the bot; then the channel post carries the bot's `?start=` link and the channel is stage 1.

## Money in Stars

- **Unit of record:** Stars, as integers, from the bot's own payment ledger; reconciled monthly against `getStarTransactions` (see below). Revenue = payments in Stars minus refunds in Stars. A Star refund (`refundStarPayment`) is a negative row in the month it happens, and the payer is not counted as paid.
- **What a Star is worth to the developer.** Bot Developer Terms 6.2.4: "Developers can receive an equivalent of 0.013 USD worth of rewards for each Telegram Star." and "Telegram determines the monetary value it assigns to Stars in its sole discretion." Use 0.013 USD as the reference value and record the date it was read. The `stars_usd_withdraw_rate_x1000` config parameter (Stars API page) is where Telegram publishes the live figure; its current value was **not read**.
- **Commission:** no general commission on Stars sales is stated in the Terms. The gap between what a user pays and 0.013 USD is the effective cut. Third-party sources put the user price of 100 Stars at about 1.69 to 1.99 USD, which implies a cut of roughly 23 to 35%; unconfirmed, do not use in calculations. The 15% fee in 6.2.6 applies only to a bot with topics in private chats enabled. Chargebacks by the payer with Apple or Google deduct the Stars from the bot's balance (`StarTransaction` description).
- **Hold and withdrawal:** Terms 6.2.4: Stars "may not become available for advertising credits or rewards for up to 21 days after their receipt." Rewards are paid through Fragment in TON (Terms 6.2.4.1, Stars API page). Third-party sources say a 1,000-Star minimum and a Fragment fee of about 5%; unconfirmed. So revenue is booked on payment day (accrual), cash is at least 21 days later, and the rubles received depend on the TON rate at withdrawal.
- **Ad credit option:** Terms 6.2.3: "each Star in your balance is worth 0.02 USD in advertising credit." Whether that credit buys Telegram Ads placements is unconfirmed; check before relying on it, and record Stars spent this way as ad spend at the same value.
- **LTV30:** Stars collected in `[first payment, first payment + 30 days)` per payer, first payment included, refunds subtracted, divided by payers of the cohort. The window is half-open, and a 30-day subscription renews at exactly +30 days, so the renewal falls outside: LTV30 is the first payment net of refunds. Renewals belong to Retention, not LTV30. At price P Stars, LTV30 cannot exceed P x 0.013 USD.
- **CAC (rubles) against LTV30 (Stars):** CAC = ad spend in rubles / new payers, as in `metrics.md`. Convert LTV30 to rubles: `Stars x 0.013 x USD/RUB`, using one stated rate source (the Central Bank rate on the day of the payment). Record the rate in the row. `LTV30 / CAC` is then in rubles on both sides. Note the model cost per user next to it if it is material.

## Active users for a bot that pushes a digest

- **Active = a user action, never a delivered message.** Counts: a tap on a card or button, a reply, a command, a settings or profile change. Does not count: any bot-initiated message (digest, reminder, paywall), a delivery receipt. Telegram has no read receipts; an action stands in for "opened".
- DAU = average of daily unique active users in the month; WAU = rolling 7 days; MAU = month. Stickiness = DAU/MAU, read as a flag exactly as in `metrics.md`. Write the exact event list in `<worktree>/metrics.md`.
- **Blocked-bot rate** = users who blocked the bot / users who were delivered at least one digest, per start cohort, plus the share who blocked within 7 days of first delivery. Bot API: for private chats `my_chat_member` "is received only when the bot is blocked or unblocked by the user". A bot that does not subscribe to that update learns of a block only when a send fails; record the block time and the unblock. Rising early blocks with flat clicks point at the digest, not the ad.

## Retention for a Telegram subscription

- A subscription is a 30-day Star subscription (`subscription_period` "must always be 2592000 (30 days)"). Revenue retention per `metrics.md`: cohort = payers of month M-1; revenue in M from them / revenue in M-1.
- **Renewal rate** = payers whose next 30-day charge succeeded / payers whose period ended. **Cancellation** = renewal switched off by the user or the bot (`editUserStarSubscription`); record its date, since a canceled user still has paid access and is not yet churned. **Refund** = money back within the refund window; it removes the payer from "paid", cancels renewal, and appears in LTV30.
- Report three numbers per cohort: renewal rate, cancel rate, refund rate. A payment that fails at renewal is churn, labelled "failed".

## What Telegram reports and what must come from the bot's database

| Question | Source |
|---|---|
| Impressions, clicks, spend | Telegram Ads dashboard (login required, not readable by this repo; which fields it shows for a bot link is unconfirmed) or the post's channel stats |
| Starts, consent, trial, digests, actions, blocks | **own database only**; no official per-bot start or block statistics were found (users keep requesting them at bugs.telegram.org) |
| Payments, refunds, balance | Stars API: `getStarTransactions` (`offset`, `limit` 1-100; fields `id`, `amount`, `nanostar_amount`, `date`, `source`), `getMyStarBalance`; `SuccessfulPayment` carries `is_recurring`, `subscription_expiration_date` |
| First payment vs renewal | the bot's own ledger, not Telegram's `is_first_recurring` (Telegram is reported to set it again after a cancel) |
| Renewal state | `BotSubscriptionUpdated` updates, stored by the bot |

Reconcile monthly: ledger payments and refunds in Stars must equal the sum of `getStarTransactions` for the month. A difference is an incident, not a rounding.

## Stop rule for a paid test

Set before spending, written in the project's `metrics.md`:
1. **Cap** in rubles and an end date. **CAC ceiling** = LTV30 in rubles (first payment net of the assumed refund share), minus cost per user.
2. **Tranches (rule here).** Because a payer appears at least trial + refund window (for example 14 days) after Start, release the next tranche only when the previous cohort is final. Do not keep spending while a cohort matures.
3. **Stop at once** on any of: the cap is reached; spend has reached 3 x the CAC ceiling with zero final payers (if the true CAC were at the ceiling, three payers would be expected and zero has a probability near 5%, e^-3); a placement has produced starts but its payload cannot be matched (tracking broken: fix tracking before buying).
4. **Hold, do not scale,** when LTV30 / CAC < 1; scale only at 1 or above, as in `metrics.md`.
5. **Diagnose which stage broke** with the stage rates, never with views or likes; a drop at click > start is an ad or link problem, at consent or profile it is the bot's first minutes, at paid it is price or value.

## Per-project record (bot)

```markdown
# <botName>: metrics
Active event: <list of user actions that count>
Money: Stars; 1 Star = 0.013 USD (read <date>, Terms 6.2.4); USD/RUB = <rate source>; reporting currency RUB.
Trial: <days>. Refund window: <days>. Price: <Stars> per 30 days. Cohort final after: <trial + refund days>.

| Start month | Ad spend RUB | Starts | Consent | Trial started | First digest | Active wk1 | New paying | Conversion (start-based) | CAC RUB | LTV30 Stars | LTV30 RUB | LTV30/CAC | Renewal / cancel / refund | Revenue retention | DAU / WAU / MAU | Blocked <=7d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 / 0 / 0 | n/a |

Per-source table: same stage columns, one row per `src_` label, plus `none`. Notes: <campaign, price, release, tracking incidents>.
```

Raw inputs are Ad spend, Starts and New paying; the rest come from the bot's database, the Stars ledger and the platform export. Write "n/a" where undefined, never 0.
