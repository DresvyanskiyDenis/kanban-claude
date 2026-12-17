# Tooling for distribution and analytics: what to adopt, how to wire it, what it costs

This guideline picks the MCP servers, CLIs and APIs the marketer should use to (A) publish or schedule content after the owner approves it and (B) read the numbers `metrics.md` needs. It is a decision document: nothing here is installed or configured. Research date: 2026-11-13. Prices, quotas and review rules change often; every figure below was read from the linked page on that date, and anything I could not confirm is marked "not verified". SEO auditing is covered by the `claude-seo` plugin and is not repeated; only how search-performance data gets read is.

## How wiring works in Claude Code (applies to every option below)

Facts taken from the [MCP docs](https://code.claude.com/docs/en/mcp) and [permissions docs](https://code.claude.com/docs/en/permissions):
- **Where servers live:** a project `.mcp.json` (committed). It supports `${VAR}` and `${VAR:-default}` in `command`, `args`, `env`, `url` and `headers`. In interactive sessions Claude Code asks before using a project server. In `claude -p` and Agent SDK runs it loads them **without asking**, so an unattended run has every configured server.
- **Credentials:** the docs describe expansion from the process environment and do not mention loading a `.env` file. So the repo holds only `${POSTIZ_API_KEY}`-style placeholders; the values live in a file outside the repo (for example `~/.config/kc/kc-marketing/.env`, mode 600) that the shell exports before `claude` starts. A project `.env` also works if you export it yourself; either way add `Read(./.env)` to `permissions.deny` and keep it in `.gitignore`.
- **Restricting tools:** rules are `mcp__<server>__<tool>`, `mcp__<server>__*` and `mcp__<server>`. Deny and ask rules accept globs in the tool name. Allow rules for MCP tools take no argument specifier. A settings file **cannot match on a tool's arguments** for MCP tools (such rules are skipped); argument matching works only with the `--disallowedTools` CLI flag. Consequence: if one tool carries both a safe and an unsafe mode, a per-call `ask` is the only settings-level gate. Hooks could inspect arguments; I did not verify the hook input for MCP tools today, so treat that as an option to test.
- **Default stance for this repo:** read-only servers are `allow`ed by tool name; every tool that posts, publishes, sends or spends is in `ask`, and the ones that must never run unattended are in `deny`. A prompt injection in fetched content (comments, search results) can steer an agent that holds write tools, so the write tools stay behind `ask` even for a read-mostly server.

## Part A: publishing and scheduling

### A1. Schedulers (self-hostable)

| | Postiz | Mixpost Lite | Mixpost Pro |
|---|---|---|---|
| Licence | AGPL-3.0 ([repo](https://github.com/gitroomhq/postiz-app)) | MIT ([repo](https://github.com/inovector/mixpost)) | Paid licence, $299 one time, 1 year of updates ([pricing](https://mixpost.app/pricing)) |
| Activity | v2.26.0, last push 2026-11-13 | v2.6.0, last push 2026-03-16 | same codebase line; update period 1 year |
| Networks | 34 per [docs](https://docs.postiz.com/introduction); README lists Instagram, YouTube, LinkedIn, Reddit, TikTok, Facebook, Pinterest, Threads, X, Mastodon, Bluesky, Discord, Slack, Dribbble | Facebook Pages, X, Mastodon only | Adds Instagram, LinkedIn, YouTube, TikTok, Pinterest, Threads, Bluesky, Pixelfed, Google Business Profile |
| API | Public REST API, CLI (`postiz`), Node SDK `@postiz/node` | not listed | Included |
| MCP | Yes, in the same repo; hosted at `mcp.postiz.com`, and on a self-hosted instance via your own host (snippet did not render in the docs; the host swap is my reading) | not listed | Included |
| Draft / approval | `schedulePostTool` takes `draft`, `schedule`, `now`; API `type` accepts `now`, `schedule`, `draft`; status endpoint moves draft to queue | not listed | "Approval flow" listed |
| Host cost | Postgres 14+, Redis 6+, Temporal (bundled in the official compose); floor 2 vCPU / 2 GB, 4 GB recommended ([requirements](https://docs.postiz.com/self-host/installation/system-requirements.md)) | PHP/Laravel app (footprint not verified) | same |
| Network app setup | You register a developer app per network and supply its keys; the platform's own review rules still apply ([providers](https://docs.postiz.com/self-host/providers/overview.md)) | same | same |

Other candidates: only two were evaluated in depth. A search found FeedHive (self-hosted Laravel, API, no MCP) and TryPost (no API or MCP details found); both not verified. The MCP-native schedulers found (Blotato and similar) are hosted, paid and mostly closed. The real comparison is Postiz against Mixpost Pro at $299; Mixpost Lite has no API, so an agent cannot use it.

**Postiz specifics that matter for approval gating**
- The MCP exposes 17 tools ([reference](https://docs.postiz.com/mcp/tools.md)). The write ones: `schedulePostTool`, `postSettingsTool`, `uploadFromUrlTool`, `generateImageTool`, `generateVideoTool`, `clippingTool`. None deletes anything. **`schedulePostTool` carries draft, schedule and publish-now in one tool**, so no tool allow-list can allow drafts and block publishing. Also the same API key can move a draft to the queue (`PUT /posts/{id}/status`). The gate is therefore a per-call `ask` on `schedulePostTool` plus the rule "agent uses `type: draft` only", not a credential limit. A key with narrower scopes: not verified (docs show one key per organisation).
- Self-hosted create-post rate limit is 90 requests/hour (`API_LIMIT` changes it).
- Auth to the MCP: API key in the URL path or `Authorization: Bearer` header (use the header form so the key is not in a URL); the hosted server also offers OAuth.
- AGPL matters only if you modify it and offer it to others; running it unmodified for your own projects is the plain case (not legal advice).

### A2. Direct platform routes

Use these when a network is not worth a scheduler, or when the scheduler's own app setup is the same work anyway. "Native gate" is a state that exists before anything is public.

| Platform | Route and tier today | Approval or review | Video upload, personal account | Native gate |
|---|---|---|---|---|
| X | [Official API](https://docs.x.com/x-api/getting-started/pricing): pay per use, credits bought up front. Create post $0.015, **with a URL $0.200**, post read $0.005, owned reads $0.001. No free tier on that page. Spend limit per billing cycle can be set | Developer account and payment card; review not verified | Media upload not checked: not verified | None verified |
| LinkedIn | [Posts API](https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api). Member posts need `w_member_social`; company page posts need `w_organization_social` | The "Share on LinkedIn" product grants `w_member_social` and is added in the developer portal ([page](https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin), last updated 2023; whether approval is needed: not verified). Community Management API is by application; its Development tier allows 500 calls/day per app and 100 per member, must be finished within 12 months ([access tiers](https://learn.microsoft.com/en-us/linkedin/marketing/increasing-access)). Marketing API version 202511 is sunset on 2026-11-16, so use a current `Linkedin-Version` | Yes, video via register-upload (Share on LinkedIn) or Videos API | **None at creation:** `lifecycleState` accepts only `PUBLISHED` on create. Share on LinkedIn: 150 requests/day per member |
| Reddit | Data API. Official pages returned 403 to me | Third-party sources say approval is required before any new access and commercial use needs an agreement: **not verified** | Not verified | Not verified |
| Bluesky | AT Protocol API, no approval step known | Not verified | Not verified | No native schedule or draft that I verified; queue it in Postiz |
| Mastodon | Per-instance API, app registered in your account | None | Media size limit is per instance: not verified | **Native scheduling:** `scheduled_at` on `POST /api/v1/statuses`, at least 5 minutes ahead, scope `write:statuses` ([docs](https://docs.joinmastodon.org/methods/statuses/)) |
| YouTube (Shorts) | [Data API v3](https://developers.google.com/youtube/v3/revision_history) `videos.insert`. Upload cost fell from about 1600 to about 100 units on 2025-12-04; from 2026-06-01 it has its own quota bucket, default 100 inserts/day per the [quota page](https://developers.google.com/youtube/v3/determine_quota_cost) | OAuth consent screen. **Since 2026-11-02, uploads from unverified projects are no longer forced private and default to public.** Always send `privacyStatus` explicitly | Yes, by API for your own channel | `privacyStatus: private`. Scheduled `publishAt`: not verified |
| TikTok | [Content Posting API](https://developers.tiktok.com/doc/content-posting-api-get-started): Direct Post, or Upload to inbox | Unaudited clients: "all content ... restricted to private viewing mode" until an audit. Inbox upload (`video.upload`) has no audit requirement stated | File upload or `PULL_FROM_URL` from a verified domain. Personal account: not verified | **Inbox upload:** the video lands in the user's TikTok inbox and the user finishes the post in the app ([reference](https://developers.tiktok.com/doc/content-posting-api-reference-upload-video)). Limits: 6 requests/min per token, 5 pending/24 h |
| Instagram | [Graph API content publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/): Reels via `media_type=REELS` and a public `video_url` | Needs an Instagram professional account linked to a Facebook Page; permission `instagram_content_publish` or `instagram_business_content_publish`. Whether App Review is needed for your own account: not verified (third parties say a tester role in development mode is enough) | Yes, as above | None. Limit 100 API posts per 24 h (the docs also say 50 in places) |

Reading the table: only Mastodon, TikTok (inbox) and YouTube (private) give a real native gate. X and Reddit carry cost or approval friction for little reach gain for a solo developer. LinkedIn has no draft, so approval must happen before the API call.

### A3. MCP servers for publishing

| Server | Publisher | Repo | Licence | Last commit | Auth | Write tools |
|---|---|---|---|---|---|---|
| Postiz MCP | Postiz (first-party) | [gitroomhq/postiz-app](https://github.com/gitroomhq/postiz-app) | AGPL-3.0 | 2026-11-13 | API key (path or Bearer), OAuth on hosted | Six, listed in A1; `now` cannot be separated from `draft` |
| X API MCP (`xmcp`) | `xdevplatform` org on GitHub; whether official: not stated | [xdevplatform/xmcp](https://github.com/xdevplatform/xmcp) | No licence file detected | 2026-04-09 | Bearer token plus OAuth1 consumer keys; OAuth2 optional | Exposes the OpenAPI spec as tools including `createPosts`, `deletePosts`, `likePost`, `followUser`. Restrict with `X_API_TOOL_ALLOWLIST` (applied at startup) and with Claude Code deny rules |

I name no third-party LinkedIn, Instagram, TikTok or Reddit MCP server: none was checked, and a third-party server with write access to a social account is the highest-risk item in this document. If one is ever adopted, run it only with `ask` on every write tool and a token limited to the one account.

### A4. How to keep every route approval-gated

1. The agent only ever produces a **draft**: Postiz `type: draft`, or a file in `<worktree>/posts/` (text, media path, target network, UTM-tagged link, intended time).
2. Publishing is a separate step by the owner: moving the draft to the queue in the Postiz UI, tapping Post in the TikTok inbox, or an `ask` prompt the owner reads and accepts for that one call.
3. Settings: `mcp__postiz__schedulePostTool` and `mcp__postiz__postSettingsTool` in `ask`; `mcp__postiz__generateVideoTool` and `mcp__postiz__clippingTool` in `ask` (they spend credits); the read tools (`integrationList`, `postsListTool`, `integrationSchema`, `mediaListTool`) in `allow`.
4. Every link carries a UTM tag (see `metrics.md`); X charges $0.20 for a post with a URL, so link posts there are a cost decision.

```jsonc
// .mcp.json (example only, not installed)
{ "mcpServers": { "postiz": {
    "type": "http",
    "url": "${POSTIZ_URL}/mcp",
    "headers": { "Authorization": "Bearer ${POSTIZ_API_KEY}" } } } }
// settings: permissions.ask  = ["mcp__postiz__schedulePostTool", "mcp__postiz__postSettingsTool"]
//           permissions.deny = ["Read(./.env)"]
```

### A5. Recommendation

**Default: self-hosted Postiz on the owner's own server, agent creates drafts through its MCP, the owner queues them.** Reason: one credential set and one approval surface (the calendar) for every network, the only option that is open source, has an official MCP and covers the short-video networks. Cost: the host (2 vCPU / 2 GB floor, 4 GB advised, with Temporal) plus the per-network developer-app work, which is unavoidable for any scheduler. Start with the networks that need no review and add the rest one at a time: Mastodon, Bluesky, a LinkedIn personal profile, then YouTube; add TikTok only after an audit, using the inbox flow until then.

**Cheaper fallback: the agent prepares, the human posts.** The agent writes post files and exports the video; the owner pastes them into each app. This costs nothing, needs no keys, and has no write surface. It is the right start for the first project, and Postiz is worth adding once the weekly post count makes the pasting the bottleneck. Mastodon's native `scheduled_at` and TikTok's inbox upload are cheap direct additions in between.

## Part B: reading results

### B1. Product and web analytics (self-hostable)

Needs from `metrics.md`: unique visitors per month (metric 2), conversion events, and logged-in users with an active event per day, week and month (metric 5).

| | Plausible CE | Umami | Matomo | PostHog |
|---|---|---|---|---|
| Licence | AGPL-3.0 product; the [community-edition](https://github.com/plausible/community-edition) deploy repo is MIT | MIT | GPL-3.0 | Repo licence reported as NOASSERTION: not verified |
| Footprint | Docker, ClickHouse and Postgres; 2 GB RAM recommended; CPU needs SSE 4.2 or NEON | Not verified | Not verified | Hobby deploy: 2 GB handles about 100k events/month, 4 GB advised, not for production; other sources say 8 GB or more (mirror pages, not posthog.com) |
| Unique visitors | Per-day hash with a daily-rotating salt, so a monthly total is not a true deduplicated count ([GitHub discussion](https://github.com/plausible/analytics/discussions/970), [data policy](https://plausible.io/data-policy) not readable by me) | Not verified | Not verified | Person-based |
| Conversion events | Goals/custom events: not re-verified | `umami.track('name', {data})` ([docs](https://docs.umami.is/docs/tracker-functions)) | Goals: not re-verified | Yes (product events) |
| DAU/WAU/MAU by user | No: no cross-day identity by design | `umami.identify('id')` sets a Distinct ID on the session | Not verified | Yes, its core use |
| Read API | Stats API; availability on CE: third-party says yes, official page unreadable to me, not verified | REST; self-hosted needs a login token, Cloud an API key ([docs](https://docs.umami.is/docs/api)) | Reporting API with `token_auth` | REST API, personal key |
| Cookie-less | Yes (anonymous visitors) | Yes per its description | Optional cookie-less mode | Cookies by default, configurable |
| MCP, read-only | Third party only (B5) | Third party only | **First-party plugin** (B5) | **First-party, hosted** (B5) |

**Better current choice for metric 5: the product's own database.** If the product already stores an event row per user action, DAU/WAU/MAU is one SQL query on the app's own database with no new tool, no consent question for a second tracker, and exact user ids. This is my judgement, not a finding from a source; it fits `metrics.md` ("define the active event per project").

**EU consent.** Cookie-less operation covers anonymous visitor counting only; logged-in, identified usage is a different case. Whether cookie-less analytics needs consent in Germany under § 25 TDDDG is contested: vendor blogs that say consent is unnecessary are vendors, and I could not retrieve a primary German source (the Matomo FAQ page I tried returned 404). I found no primary text of the DSK guidance. Legal status: **not verified**; get a lawyer's view per project before launch. Self-hosting inside the EU answers data residency, not consent.

### B2. Search performance

| | Google Search Console | Bing Webmaster Tools |
|---|---|---|
| API | Search Analytics query API, up to 25,000 rows per request ([how-to](https://developers.google.com/webmaster-tools/v1/how-tos/search_analytics)); read scope, retention and freshness not shown on that page: not verified | JSON API with an API key, sent as an `apikey` parameter (seen in community code; official page not retrieved: not verified). Methods include `GetQueryStats`, `GetPageStats` |
| Auth for an agent | OAuth, or a service account added as a user on the property, read-only scope | API key generated in the account |
| MCP | No first-party server found (one vendor says none exists). Third party: [AminForou/mcp-gsc](https://github.com/AminForou/mcp-gsc), MIT, last commit 2026-11-06, read-only by default, destructive tools gated by `GSC_ALLOW_DESTRUCTIVE`; `manage_sitemaps` can submit or delete sitemaps, so deny it | Third-party servers exist; none evaluated |
| Risk | Read scope means no write surface. Prefer a service account with read-only access over a personal OAuth login | The API key may also permit submitting URLs: not verified |

**Observing AI-assistant citations today.** There is no first-party source for ChatGPT, Perplexity or Claude citations.
- Bing Webmaster Tools **AI Performance** (public preview from 2026-02-10 per the [Bing blog](https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview)): citations from Copilot, Bing summaries and some partners; no API, no MCP (Microsoft said API support is on a backlog, via a third-party report). UI and CSV export only. Later preview reports (Intents, Topics, Citation Share, Compare) have conflicting availability reports: not verified.
- Google Search Console has a generative-AI report (launched 2026-06-03 per third parties): impressions only, no clicks or position, no AI Overviews versus AI Mode split, and already counted inside normal totals, so never add the two. Whether the API exposes it: not verified.
- Referrer traffic from AI assistants in the web analytics tool: not verified; check what referrer the tool records for `chatgpt.com` visits before relying on it.
- Third-party prompt-sampling tools exist, are paid, and were not evaluated.
- Treat all of these as diagnostics, per `metrics.md`: they never become a goal.

### B3. Revenue (read-only reporting only)

Needs: per-customer payments by month, net of tax and refunds, to compute retention (1), new payers (2, 3) and LTV30 (4). That is payment-level rows, not dashboard widgets.

| Provider | MCP | Auth and read-only control | Notes |
|---|---|---|---|
| Stripe | Official remote server `https://mcp.stripe.com` ([docs](https://docs.stripe.com/mcp)); repo [stripe/ai](https://github.com/stripe/ai), MIT, last commit 2026-11-13 | OAuth, or an **Agent API key** created for the purpose. **From December 2026 the server rejects full secret keys and restricted keys without the agent tag; migrate by 2026-11-30.** Per-environment permissions when using OAuth | Tools `stripe_api_read` and `stripe_api_write` are separate: deny `mcp__stripe__stripe_api_write` and the Treasury tools (`send_money`, `transfer_money`, `convert_currency`, `setup_recipient`). Some actions also need human confirmation in the Dashboard. Sandbox keys for test mode |
| Paddle | Official remote server `https://mcp.paddle.com/mcp` (sandbox `https://sandbox-mcp.paddle.com/mcp`, API key only) ([docs](https://developer.paddle.com/sdks/ai/paddle-mcp)). The old [PaddleHQ/paddle-mcp-server](https://github.com/PaddleHQ/paddle-mcp-server) repo (Apache-2.0) is marked deprecated | OAuth (starts read-only, adjustable under Paddle > Connectors > MCPs) or API key. The server does not gate destructive operations | Tools are generic (`search`, `execute`, `show_metrics_chart`), so a Claude Code allow-list cannot split read from write. Scope the API key to read permissions and keep the server in `ask` |
| Polar | Official remote server `https://mcp.polar.sh/mcp/polar-mcp` ([docs](https://polar.sh/docs/integrate/mcp)); no public repo found | OAuth. Append **`?readonly=true`** to allow only reads | Generic `execute` tool, so rely on the URL flag, not tool names |
| Lemon Squeezy | None official found. Community servers exist; one advertises a read-only flag | API key; read-scoped keys: not verified | Stripe bought Lemon Squeezy in 2024; a Stripe merchant-of-record product reportedly entered preview in 2026 (third party, not verified). Check the roadmap before choosing it for a new project |

Stripe also has `stripe_analytics` (preview) and per-API reads. For the metrics file, a small script that lists charges, invoices and subscriptions with a read-only key and writes a CSV is more reproducible than asking an agent to page through the API; the agent then reads the CSV. VAT handling: a merchant-of-record provider reports revenue net of its fees and tax differently from Stripe; record which in the project's `metrics.md` currency note.

### B4. Ads reporting

| Platform | Server | Auth and approval | Read-only? |
|---|---|---|---|
| Google Ads | Official [googleads/google-ads-mcp](https://github.com/googleads/google-ads-mcp), Apache-2.0, last commit 2026-11-10 | Application Default Credentials; developer token: the README does not mention it, so confirm. Access levels ([docs](https://developers.google.com/google-ads/api/docs/access-levels)): Explorer (production capped at 2,880 operations/day, automated review), Basic (15,000/day, brand verification), Standard (unlimited, manual audit about 10 business days) | **No.** Tools `search`, `get_resource_metadata`, `list_accessible_customers` plus write tools `create_asset`, `upload_video_asset`, `manage_labels`, `manage_label_associations` (propose-then-confirm). Disable with `labels: false` and `assets: false` in `tools_config.yaml` and deny the four tool names |
| Meta | Official hosted `https://mcp.facebook.com/ads` ([docs](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started)); open beta since 2026-04-29 per third parties | OAuth, user token or system-user token (Employee role). Permissions `ads_mcp_management` plus `ads_read` or `ads_management`. The docs say no Meta app is required, yet the Claude Code command takes `--client-id <META_APP_ID>`: unresolved, check on setup. EU availability: not stated | Not stated. Grant `ads_read` only and the server should not be able to write; tool names not verified, so deny by pattern after listing them |
| Microsoft Advertising | Official read-only pilot reported by third parties (launched about 2026-06-17); official page not found: not verified | Reported OAuth through Azure AD | Reported yes; not verified |
| TikTok | Official MCP reported (May 2026) by trade press; endpoint not confirmed: not verified | Marketing API app needs approval (reports of 2 to 14 days); advertiser must grant your app access | Not verified |
| Reddit | No official MCP found. Ads API v3 reporting; self-serve advertisers get basic reporting, management needs partner status (third party) | Not verified | Community read-only servers exist; none evaluated |

Every ad-platform server with a write tool is a spend risk. The rule for this repo: a third-party ad server gets read-only tokens, every write-capable tool is denied, and `metrics.md` already allows a manual spend log (one line per month per platform from the invoice), which carries no risk at all.

### B5. MCP servers for analytics and search

| Server | Publisher | Repo | Licence | Last commit | Auth | Write tools |
|---|---|---|---|---|---|---|
| Google Analytics (GA4) | Google (first-party) | [googleanalytics/google-analytics-mcp](https://github.com/googleanalytics/google-analytics-mcp) | Apache-2.0 | 2026-11-09 | ADC, `analytics.readonly` | Only with `--allow-write` and `analytics.edit` scope; do not pass the flag |
| Matomo MCP plugin | Matomo (first-party) | [matomo-org/plugin-McpServer](https://github.com/matomo-org/plugin-McpServer) | GPL-3.0 | 2026-11-05 | OAuth2 or `token_auth` Bearer | Mainly read; optional segment create/update; raw API tools off by default (enabling them can allow state changes). Marketplace lists Matomo 5.8.0-rc1 up to 6.0.0-b1, PHP 8.1+ |
| PostHog MCP | PostHog (first-party) | In the [PostHog monorepo](https://github.com/PostHog/posthog) `services/mcp`; the older `PostHog/mcp` repo is archived (2026-01) | Not verified | 2026-11-13 (monorepo) | Hosted `https://mcp.posthog.com/mcp`, login routes to US or EU | Docs show write examples; read-only mode not covered: not verified |
| Plausible MCP | Sentry (third party) | [getsentry/plausible-mcp](https://github.com/getsentry/plausible-mcp) | MIT | 2026-11-12 | Plausible API key | Query tools only, per its description; not verified |
| Umami MCP | Third party | [Macawls/umami-mcp-server](https://github.com/Macawls/umami-mcp-server) | MIT | 2026-08-15 | Cloud API key or self-hosted login | Not verified |
| Search Console MCP | Third party | [AminForou/mcp-gsc](https://github.com/AminForou/mcp-gsc) | MIT | 2026-11-06 | OAuth desktop client or service account | Read-only default; `GSC_ALLOW_DESTRUCTIVE` gates deletes; `manage_sitemaps` can submit or delete sitemaps |

Stats read by third-party analytics servers pass through that author's code with your API key. For Plausible and Umami a plain HTTP call from a short script with a read-only key is an equally good route, and removes the third party.

### B6. Recommendation: the minimum stack for a new project, in setup order

This follows the order in `metrics.md` ("Minimum tracking to set up first").

1. **Payments, read-only (metrics 1, 3, 4, and new payers for 2).** Stripe, with test mode until the pre-payment audit passes. Reading: the Stripe MCP with an Agent API key (or OAuth) restricted to read, `stripe_api_write` denied; or a small script plus read-only key writing a CSV. If a merchant-of-record is chosen for VAT: Paddle (key scoped to read) or Polar (`?readonly=true`). Cost: no fee for the MCP itself.
2. **Visitors and conversion events (metric 2).** Umami self-hosted on the owner's own server, MIT, with `track` events for sign-up and checkout start and UTM tags on every posted link. Reason: smallest self-hosted tool that has a tracker with events and `identify`, an API, and no cookies for anonymous visits. Verify how its monthly unique count is computed before using the percentage, and at low volume read raw counts as `metrics.md` says. Alternatives: Matomo if its official MCP and a PHP stack are acceptable; Plausible if only anonymous visitor counts are needed (no user ids, no true monthly uniques).
3. **Active users (metric 5).** SQL on the product's own database, or Umami `identify`. PostHog only if funnels are wanted, preferably its EU cloud rather than a self-hosted instance that needs 4 to 8 GB.
4. **Spend log (metric 3 input).** A manual line per month per platform. Add an ads API only once spend is large enough that the manual line becomes error-prone; the first candidate is Google Ads MCP with write tools disabled.
5. **Search diagnostics.** Verify the site in Google Search Console and Bing Webmaster Tools, and give the agent read access: a service account plus the read-only GSC server (sitemap tool denied), and the Bing API key. Not part of the five metrics; it explains traffic changes.

Cost summary: the stack in steps 1 to 3 has no licence fee. The costs are hosting on the owner's own server (Umami and Postgres, plus Postiz with Temporal if A5 is adopted), X credits if X is used ($0.015 to $0.20 per post), the Mixpost Pro $299 only if chosen over Postiz, and your time for developer-app setup.

## Credentials and settings layout (proposal, nothing created)

Rules that hold for every route above:
- **One env file outside the repo** (suggested `~/.config/kc/kc-marketing/.env`, mode 600), exported by the shell before `claude` starts. `.mcp.json` holds placeholders only. A project `.env` is acceptable if it is in `.gitignore` and `Read(./.env)` is denied; the file name does not matter, the repo must never contain values.
- **One key per purpose and per direction.** Read keys (payments, analytics, search) are separate from write keys (scheduler, social). A read key must be created as read-only at the provider, not only blocked by a Claude Code rule.
- **Rotation:** note the creation date of each key next to its name (not the value) in the project's `metrics.md` or a `<worktree>/keys.md`; rotate when a key has been pasted into a chat or log.
- **Unattended runs** (`claude -p`, SDK) load project MCP servers without the approval prompt, so anything that is write-capable must be in `deny` or `ask` in a committed `.claude/settings.json` before such a run exists. `ask` in a non-interactive run has no human to answer: test what it does before relying on it (not verified).

```jsonc
// .claude/settings.json fragment (example only, not applied)
{ "permissions": {
    "allow": ["mcp__stripe__stripe_api_read", "mcp__mcp-gsc__*"],
    "ask":   ["mcp__postiz__schedulePostTool", "mcp__postiz__postSettingsTool",
              "mcp__postiz__generateVideoTool", "mcp__postiz__clippingTool"],
    "deny":  ["mcp__stripe__stripe_api_write", "mcp__stripe__send_money",
              "mcp__stripe__transfer_money", "mcp__stripe__convert_currency",
              "mcp__stripe__setup_recipient", "mcp__mcp-gsc__manage_sitemaps",
              "Read(./.env)"] } }
```

Server names in these rules (`stripe`, `mcp-gsc`, `postiz`) are whatever the `.mcp.json` key is; tool names must be checked against a live `/mcp` listing before the rule is trusted, because a misspelt `deny` fails silently open. The `mcp__mcp-gsc__*` allow is too broad if the server exposes its destructive tools without the env flag; list the tools first and allow them by name.

## Exact next steps, in order

Each step is something the owner does or approves; the agent prepares the text and commands.
1. **Decide** the items in the list below this section (scheduler, analytics, networks, payments).
2. **Create the env file** outside the repo, empty, mode 600. Put the variable names from decision 7 in it as the keys arrive.
3. **Payments first:** create the Stripe test-mode Agent API key (or the Paddle sandbox / Polar read-only connection). Add the Stripe server to `.mcp.json` with the header `Authorization: Bearer ${AGENT_API_KEY}`, apply the deny rules above, list the tools in `/mcp`, and check that `stripe_api_write` is refused.
4. **Analytics:** run Umami in Docker on the owner's own server behind its tunnel. Add the tracker snippet and the sign-up and checkout events to the first project. Confirm in the Umami UI that a test visit with a UTM tag shows up.
5. **Search:** verify the site in Search Console and Bing Webmaster Tools, create a read-only service account for Search Console, add it as a user on the property, then add the read-only GSC server. Export the Bing AI Performance CSV by hand once a month until an API exists.
6. **Publishing, fallback first:** have the agent write `<worktree>/posts/*.md` files for two weeks and post by hand. Record in `metrics.md` how long that takes; that number is the case for Postiz.
7. **Publishing, scheduler:** if adopted, deploy Postiz with its compose file on the owner's own server, connect Mastodon and Bluesky first, create one draft through the MCP, confirm the `ask` prompt appears on `schedulePostTool`, and confirm nothing leaves the draft state without the owner moving it.
8. **Review this file** when the Stripe key cutoff (2026-11-30), the next LinkedIn version sunset or a Postiz major release passes; every price and quota here has a one-quarter shelf life.

## Risk summary

| Item | Worst case if misused | Control |
|---|---|---|
| Postiz MCP with a write key | A post goes public under the owner's name, or video credits are spent | `ask` on write tools, drafts only, the owner queues in the UI |
| X API | Pay-per-use credits drained (link posts cost $0.20 each) | Prepaid balance and a spend limit per billing cycle |
| Third-party social or ad MCP | Unreviewed code holds a token that can post or spend | Do not adopt; if forced, read-only token, deny every write tool |
| Stripe MCP | Refund, price change or Treasury transfer | Agent key, `stripe_api_write` and Treasury tools denied |
| Paddle or Polar generic `execute` tool | A write slips through because tool names cannot be split | Read-scoped key, Polar `?readonly=true`, server in `ask` |
| Google Ads MCP | Asset upload or label changes on a live account | `tools_config.yaml` flags off, four tool names denied |
| Unattended `claude -p` run | Project servers load without a prompt | Deny and ask rules committed before any scheduled run |

## Decisions for the owner

1. **Scheduler:** Postiz on the owner's own server (default), Mixpost Pro at $299, or no scheduler and the manual fallback for the first project. Also: is a 2 vCPU / 4 GB slice with Temporal acceptable on the owner's own server?
2. **Which networks first** and which accounts to create developer apps for: Mastodon, Bluesky, LinkedIn personal profile, YouTube channel, TikTok (audit effort), Instagram (needs a professional account and a Facebook Page). Is X worth a prepaid credit balance with a spend limit, and what limit?
3. **Approval design:** accept per-call `ask` on `schedulePostTool` plus a "drafts only" rule, or invest in a hook that blocks `type` other than `draft` (needs a test).
4. **Analytics:** Umami (default), Matomo or Plausible; and metric 5 from the product's own database or through `identify`.
5. **Payments:** Stripe, or a merchant-of-record (Paddle, Polar) for VAT. Before 2026-11-30, if any Stripe key is already used with the MCP, replace it with an Agent API key.
6. **Consent:** who decides, per project, whether the visitor counter needs a consent banner under § 25 TDDDG (a lawyer's view).
7. **Keys to create (names only, never in the repo):** `POSTIZ_URL` and `POSTIZ_API_KEY`; a read-only payment key; a Google service account with Search Console access; a Bing Webmaster API key; Umami login or API key. Where the env file lives (`~/.config/kc/kc-marketing/.env` suggested).
8. **Ads:** stay on a manual spend log for now, or set up Google Ads (developer token at Explorer level) first.

## Not verified (as of 2026-11-13)

Reddit Data API terms and any Reddit Ads access rule; Bluesky rate limits and app-password details; Mixpost's Pro code licence; Mixpost host footprint; Umami, Matomo and Plausible footprints and their unique-visitor methods; Plausible Stats API on CE and Plausible goals; X media upload and app review; whether LinkedIn's Share on LinkedIn needs approval today; Instagram App Review for own account; TikTok personal-account posting; YouTube `publishAt`; Bing Webmaster API official documentation and key scope; the Search Console generative-AI report in the API; Microsoft Advertising and TikTok Ads MCP servers (third-party reports only); Meta Ads MCP read-only behaviour, tool names and EU availability; Lemon Squeezy key scoping and roadmap; Stripe Managed Payments status; PostHog licence and MCP read-only mode; self-hosted Postiz MCP URL path; whether a Postiz API key can be scoped; hook access to MCP tool arguments; German consent rules for cookie-less analytics.
