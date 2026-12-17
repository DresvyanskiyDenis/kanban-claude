# Pre-payment gate: 23-point audit

This is the marketer's gate for any project that takes money. Run it on the project's codebase before marketing spend sends traffic to it, and again after any significant change to payment, auth or data code.

Source: Telegram post https://t.me/vibecoding_tg/4142 (the 23-point checklist and its audit prompt), fetched 2026-11-13. Item numbers are the post's. The post does not assign items to areas; the grouping below is ours, using the five areas of the post's prompt.

## The 23 items

### Design and performance
1. One design-system document that all colors, font sizes and spacing conform to.
2. Separate screens for each state: loading, no data and error.
21. Images use WebP or AVIF, and everything below the visible part of the screen loads as the user scrolls.
22. Indexes exist on the fields most often filtered by. Everything is fast on a few dozen test records, but slowdowns start at real data volumes.

### Security
3. Private keys are stored only on the server. Frontend files and Git history are checked for leaks, and every key ever exposed has been replaced.
4. Every API endpoint checks authorization and access rights on the server. RLS is enabled in the database.
5. Spending limits or alerts are set for every pay-as-you-go service (AI, SMS, email).

### Payments
6. Payment webhooks verify the signature, and receiving the same notification about the same payment again does not count it twice.
7. Refunds, cancellations and failed charges are tested in test mode. Each scenario runs once and ends with the correct status set.
8. When a trial or subscription ends, access is revoked on time.
9. When switching payments from test to live mode, the live API keys and the webhook signing secret are set up again.
10. Money amounts are stored as integers in the currency's smallest unit, as Stripe does. No floating-point numbers: in JavaScript `0.1 + 0.2` does not equal `0.3`.
11. A user double-clicking the submit button creates only one order.
12. Sales tax or VAT is configured for the countries where you sell the product.

### Data
14. Daily automatic backups are set up. The Supabase free tier has none, so move to Pro or set up your own dumps. Restoring the data into a fresh database is also checked once.
15. Every database schema migration has rollback SQL prepared. The migration and its rollback are tested on a copy of production data.
16. Lists with more than 1000 records are not silently truncated. By default the Supabase API returns at most 1000 rows.
17. Time is stored as `timestamptz`, and each user's time zone is recorded in a separate column so reminders arrive in local time.
18. Soft delete is used first, and RLS hides the deleted records too. When an account is deleted, the user's data is permanently erased.
19. Users can export their own data.
20. Names with apostrophes, emoji or right-to-left text do not cause errors in input fields.

### Operation after launch
13. The terms of use and the privacy policy match how the app actually works.
23. Error monitoring is connected, so you are the first to know about problems as they occur.

## Product facts checked on 2026-11-13

Both Supabase facts still hold; the items stay as written. These are Supabase-specific wordings: for a project on another database, judge the item by its principle (backups exist and restore, lists are paginated).

- Item 14: Supabase backs up Pro, Team and Enterprise projects daily (7, 14 and 30 days of retention); Free plan backups are not available for download, and the docs recommend regular `supabase db dump` exports kept off-site. Enabling the Point-in-Time Recovery add-on replaces the daily backups. Sources: https://supabase.com/docs/guides/platform/backups (page updated 2026-11-12), https://supabase.com/docs/guides/platform/going-into-prod
- Item 16: `api.max_rows` defaults to 1000; the client reference says it can be changed in the project's API settings, so check the actual setting for the project. Sources: https://supabase.com/docs/guides/cli/config, https://supabase.com/docs/reference/python/limit

## Not in the source

Our additions, kept out of the 23. Auditors report them separately as advice, not as pass/fail.
- Rate limits or bot protection on sign-up and checkout, against card testing and abuse.
- Alerting on failed webhook deliveries, and a periodic reconciliation of provider payments against the database.
- On Supabase Free, projects with low activity can be paused, and auth emails need custom SMTP for real volume (https://supabase.com/docs/guides/platform/going-into-prod). Check hosting and plan limits against the expected campaign traffic.
- A visible way for customers to cancel, get a refund and reach support.

## Audit procedure

The orchestrator runs this audit; a project does not get ad spend until it is done.

1. Hand the project's code path and the 23 items to five read-only auditors, one per area above: design and performance; security; payments; data; operation after launch. They report only on their own items.
2. Rules for every auditor:
   - Change nothing. No fixes, no migrations, no config edits.
   - Each item gets one status: `pass`, `fail` or `needs owner confirmation`.
   - For `fail`, give the file and line where the problem is. For `pass`, name the file and line that shows it.
   - An item that can only be checked in a service dashboard (Stripe, Supabase, hosting, DNS, ad accounts) is `needs owner confirmation`, with numbered step-by-step instructions the owner can follow.
   - Backups and restores are tested only on a test database. Payments are exercised only in test mode.
   - No production data is read or changed. No live keys are used.
3. The orchestrator merges the five reports into one table and shows it to the owner. Nothing is fixed until the owner has seen the table and said so.
4. After the owner agrees, fixes are made, the failed and unconfirmed items are re-audited, and the file is updated.
5. Gate rule: while any item is `fail` or `needs owner confirmation`, no marketing spend starts, unless the owner writes in the audit file that the risk is accepted.

### Output table

```markdown
| # | Area | Item (short) | Status | Evidence (file:line) | Owner action |
|---|---|---|---|---|---|
| 6 | Payments | Webhook signature and idempotency | fail | src/api/stripe-webhook.ts:41 | none yet |
| 14 | Data | Daily backups, restore tested | needs owner confirmation | n/a (dashboard) | steps below |
```

Below the table, one numbered instruction block per dashboard-only item, then the "Not in the source" findings.

## Where the result is stored

`<worktree>/pre-payment-audit.md`, one dated section per run, newest first:

```markdown
## Audit 2026-11-13 (commit <hash>)
<table>
<owner steps>
Owner decision: <proceed / fix first / risk accepted: which items and why>
```
