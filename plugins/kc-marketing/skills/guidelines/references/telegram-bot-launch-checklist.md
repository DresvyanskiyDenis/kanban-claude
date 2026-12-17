# Telegram bot: pre-launch checklist

Run before the first placement for any Telegram bot, paid or unpaid. Each line is checkable; the file after it holds the detail and the limits, which are not repeated here. Money-taking bots also pass `pre-payment-checklist.md` before spend. Reject on any unchecked line and say which.

Built from `ru-market-channels.md` (what Telegram moderators and channel owners check), `metrics-telegram-bot.md` and `creative-specs-telegram-ru.md`. The Russian-market parts apply to a bot aimed at Russian users; the rest apply to any bot. Written text in Russian goes through the Russian text-quality skill before the owner sees it.

## 1. Store front

Detail and limits: `creative-specs-telegram-ru.md` Part A row 5 and Part D "Bot store front".

- [ ] Name, @username, About and Description are set within the limits and put the main keyword and the segment first (name is truncated on mobile). Read: `ru-market-channels.md` section 1.
- [ ] Description says what the bot does and the first step, with no income, pay or guaranteed-result claim. Read: `creative-specs-telegram-ru.md` Part C.
- [ ] Description picture or video is set in BotFather and looked at in a fresh chat with the bot.
- [ ] Avatar is set and recognisable at chat-list size on a phone. Telegram Ads rejects a bot destination without profile image and About text.
- [ ] Command list is set (`setMyCommands`) and shows in the menu.
- [ ] Russian is the default localisation of Description and About for Russian traffic.
- [ ] `t.me/<bot>?start=test` pasted into a chat shows a card you looked at; keep the screenshot as the record.

## 2. First reply and time to first value

Moderators test the bot, so a silent or slow bot is rejected. Read: `ru-market-channels.md` section 2 "Moderation in practice" and "What a small advertiser gets wrong" (items 6 and 7).

- [ ] `/start` from a user who never used the bot gets a reply at once; time it, from a cold start of the process if the host sleeps.
- [ ] The first message asks for no phone number and no payment.
- [ ] A new user reaches the first useful result (the product's first value event) in a stated number of steps and minutes; write the number and the event name in the project's `metrics.md`.
- [ ] A user who sends free text, an unknown command or `/help` gets an answer that points back to the next step.
- [ ] If the bot needs a consent step, the payload is stored before it (item 3), so people who drop at consent are still counted.

## 3. Start payloads and first-touch storage

Read: `metrics-telegram-bot.md` section "Attribution".

- [ ] The bot parses `/start <payload>` (A-Z a-z 0-9 `_` `-`, at most 64 characters) and accepts only labels from an allowlist; an unknown label is logged truncated, not stored as a source.
- [ ] The first payload per Telegram user id is stored once and never overwritten; a later link is logged as a re-touch event only.
- [ ] No payload or a non-allowlisted one gives source `none`, reported as its own row.
- [ ] The start is written at `/start` time, before any consent step or profile question.
- [ ] A `sources.md` in the project folder lists every label with placement, creative, date and cost; a label is never reused.
- [ ] Deleting an account does not erase the source needed for CAC and LTV (keep a non-identifying label; confirm against the privacy text).
- [ ] Test each planned label by tapping its real link on a phone and finding the stored source in the database.

## 4. Funnel events

Read: `metrics-telegram-bot.md` "Funnel and denominators" and "What Telegram reports and what must come from the bot's database". Telegram gives no per-bot start or block statistics, so every event below is the bot's own.

- [ ] One event per stage, each counted once per person: start, consent accepted, profile or setup done, trial started, first value delivered, active (a user action, never a delivered message), paid, renewed.
- [ ] The list of events that count as "active" is written in the project's `metrics.md`.
- [ ] Payment, refund and renewal states are recorded with timestamps, including cancel and failed renewal.
- [ ] A monthly reconciliation of the bot's Stars ledger against `getStarTransactions` exists, or a date to build it is written down.
- [ ] A cohort query by first-touch source and start month runs and returns "n/a", not 0, where undefined.

## 5. Privacy text and link

- [ ] A privacy text exists in the language of the audience and says what the bot stores (Telegram id, profile answers, events, source label, payments).
- [ ] The link to it is in the bot's Description or About, the consent step and a command (`/privacy`).
- [ ] Erasure and export are possible on request and the text says how.
- [ ] The text matches what the code does; check it against the event and source storage above.
- [ ] What applies to the operator's country was decided by the owner; it is not settled by this list.

## 6. Payment and refund, tested by a real person

Read: `pre-payment-checklist.md` items 6 to 11 and the "Not in the source" advice; Stars rules: `metrics-telegram-bot.md` "Money in Stars".

- [ ] A person other than the developer pays the real price with a real account from a phone, sees access granted, and is recorded as paid in the ledger. Test mode alone does not count.
- [ ] The same person refunds inside the window; access ends, the ledger shows a negative row and the person is not counted as paid.
- [ ] The trial ends on time and access is revoked or the first charge is made as the text says.
- [ ] Cancel, failed renewal and double-tap on pay each leave the correct state.
- [ ] How a user cancels and gets a refund, and where to reach support, is visible in the bot.
- [ ] The price, the trial and the refund window shown in the bot, the Description and every ad text are the same.

## 7. Blocked-bot signal

Read: `metrics-telegram-bot.md` "Active users for a bot that pushes a digest".

- [ ] The bot subscribes to `my_chat_member` (check that `allowed_updates` includes it) or records a block when a send fails, and stores the block and unblock times.
- [ ] Blocked-bot rate per start cohort and blocks within 7 days of first delivery can be computed.

## 8. Ready for the first placements

Read: `ru-market-channels.md` (route sections, "Realistic test" lines, "Questions to put to platforms") and `traffic-sources.md` section 6 (stop rule).

- [ ] The risk check "Telegram in Russia" in `ru-market-channels.md` was done for this audience and the answer is written in the project README.
- [ ] Decided and written in the project folder: the first route, the spend cap and end date, the question the test answers, and who pays with which method. Each spend needs the owner's OK for that action.
- [ ] Questions to platforms (who may register, payment method, bot link, restricted categories) were asked before any top-up, and the answers are noted.
- [ ] Creative and post text pass `creative-specs-telegram-ru.md` Part D for the placement; no claim in them is false for the bot.
- [ ] One payload per placement exists and is on the `sources.md` list; channels are vetted (ER, view graph, TGStat) before payment.
- [ ] A line is written for each placement on who handles ad labelling; the law itself is a separate decision.
- [ ] The stop rule from `metrics-telegram-bot.md` is written in the project's `metrics.md` before the first ruble goes out.
