# Organic distribution: unpaid ways to get the first users

This guideline lists where a solo developer can get the first users for a small product without ad spend, what each channel's written rules allow, what an AI agent may and may not do there, and a default four-week launch sequence. Use it when turning a project into a launch plan and when filling `<worktree>/distribution-log.md`. Research date: 2026-11-13. Paid channels are out of scope here.

It fits `metrics.md`: a channel is judged by the paying customers it produces and by its sign-up-to-paid ratio. Reach, upvotes and views are diagnostics only. Payments must pass `pre-payment-checklist.md` before any launch.

## How to read the evidence labels

- **Rule** quotes come from the platform's own page, with the URL. A quote marked *(summary)* came through a summarising fetch and must be re-read on the live page before anyone relies on its wording.
- **UNVERIFIED** means the page was blocked (Cloudflare, 403) or not found. Treat the channel as stricter than you think until a human has read the page.
- **ANECDOTE** means one founder or one vendor blog is the only source. Numbers from vendor blogs about reach are not benchmarks.
- The `last30days` skill was available but not run: it writes outside this repo and its first-run setup needs interactive consent, so the "what works now" evidence below comes from web search and fetched write-ups only.

## Channel map

Rank is for a typical mini project (a web tool or app, English-speaking buyers, one developer). It is a judgement from the evidence below, not a measurement. "Time" is how long until the first verdict, my estimate.

| Rank | Channel | Suits | Asset needed | Time | Automation by the agent |
|---|---|---|---|---|---|
| 1 | Niche subreddits and communities | Anything with an identifiable audience | Text post, screenshots, a real answer to a real thread | 1-7 days per post | Draft only. Human posts |
| 2 | Show HN | Developer tools, open source, tools usable without sign-up | Landing page that works without sign-up, own-words text | 1 day | Forbidden. Human writes and posts |
| 3 | Own search presence (SEO, AI-assistant citation) | Products with a recurring searchable problem | Landing page, few useful pages | 2-6 months | Draft and publish own site pages with human review |
| 4 | App and extension store listing | Mobile apps, browser extensions | Screenshots, short video, keyword-clean text | 1-4 weeks | Draft only. Human submits |
| 5 | Product Hunt | Consumer-friendly products with a visual demo | Gallery images, demo video, tagline | 1 day, long tail weak | Human posts. API is read-oriented |
| 6 | Free directories and indie launch sites | Everything, for backlinks and a small steady trickle | Logo, one-liner, screenshot, short description | 1-3 weeks | Human submits (forms, some paid) |
| 7 | Build-in-public social (X, Bluesky, LinkedIn, Threads, Mastodon) | Products whose builder has or can grow an audience | Short text, image or clip | Weeks | X, Threads, Bluesky possible via API. LinkedIn forbidden |
| 8 | Short-video (Shorts, TikTok, Reels) | Visual, consumer, "before/after" products | Demo video (9:16) | Days to weeks | Upload via API possible on some, private-only until audit on others |
| 9 | Newsletters and curators | Developer and indie products worth reading about | Pitch email, landing page | 1-4 weeks | Human sends |
| 10 | dev.to, Lobsters, Indie Hackers | Technical write-ups, build stories | Long article | Days | Human posts |
| Optional | Russian-speaking: Habr, vc.ru, Telegram | Only if the product serves that audience | Article in Russian, own-words | Days | Habr bans AI text. Telegram own-channel posting via Bot API |

Default pick for a typical project: Reddit (niche), Show HN if the product is for developers, the project's own search presence, the store listing if it ships in a store, then Product Hunt and free directories for backlinks. Add video and social only if there is a demo worth showing.

## Channel sections

### Reddit
- **Suits:** products with a clear user type. Pick subreddits by type: general maker showcases (r/SideProject), SaaS and startup discussion, a niche audience for the product's problem, platform subs (r/selfhosted, r/macapps, r/iOSProgramming). Each subreddit has its own rules and they differ.
- **What works:** answering the question people actually asked, then mentioning the product with disclosure. A show-your-build post where the subreddit allows it, with what it does, what is missing, and a question. 
- **Rules:** the legacy Reddit wiki says "a general rule of thumb is that 10% or less of your posting and conversation should link to your own content" and "You should not ask for votes on reddit" (https://www.reddit.com/r/reddit.com/wiki/selfpromotion; page is marked "no longer updated", so it is a norm, not current policy). The current Reddit Rules page, the Responsible Builder Policy and the Data API terms could not be fetched: UNVERIFIED (https://redditinc.com/policies/reddit-rules, https://support.reddithelp.com/hc/en-us/articles/42728983564564). Subreddit rules pages could not be fetched either: UNVERIFIED. Read each sidebar before drafting.
- **Gets removed or banned:** a link-only post from a fresh account, posting the same text in many subreddits, asking for votes, only ever linking your own domain (the wiki says that "will get an account banned from reddit"). Per-subreddit bans on AI-written posts are reported (r/SaaS, r/Entrepreneur and others) but only by an SEO blog, ANECDOTE (https://www.airanklab.com/blog/reddit-ai-search-visibility).
- **Account state:** the agent has no Reddit account. The owner's account needs history before it posts a launch; a new account posting a link is the classic removal case.
- **Result time:** first comments within hours.

### Show HN (Hacker News)
- **Suits:** things a developer can try now. Not landing pages, not fundraisers.
- **What works:** a plain title saying what it is, a first comment from the author with background and what is hard, fast replies. One indie founder's Show HN for a meeting-notes SaaS got 1 point and no sign-ups (ANECDOTE, https://www.indiehackers.com/post/i-built-a-saas-in-9-days-for-200-launched-on-hn-to-zero-signups-heres-what-actually-happened-87c39638c6, seen only in a search summary, page returned 403 to fetch). The median Show HN post scores about 2 points (vendor analysis, ANECDOTE: https://business.daily.dev/resources/hacker-news-marketing-developer-tools-show-hn-launch-day-sustained-coverage/).
- **Rules:** "Please make it easy for users to try your thing out, ideally without barriers such as signups or emails." "Don't post landing pages or fundraisers." "Please don't ask friends to upvote or comment. That's not ok on HN." (https://news.ycombinator.com/showhn.html). "Don't solicit upvotes, comments, or submissions." "Don't post generated text or AI-edited text. HN is for conversation between humans." "For the same reason, please don't automate posting." (https://news.ycombinator.com/newsguidelines.html).
- **Gets posts removed:** upvote solicitation, a sign-up wall, a marketing-sounding title.
- **Result time:** the post lives or dies in the first hours.

### Product Hunt
- **Suits:** visual products, consumer or prosumer tools. Several write-ups say it brings visits and sign-ups but few payers.
- **What works:** a prepared gallery, a clear tagline, a maker comment, replies all day. Self-hunting is allowed: "You don't need anyone else to post it for you" (https://help.producthunt.com/en/articles/17734306-1-how-product-hunt-works). Launches can be scheduled "from tomorrow up to 30 days ahead" (https://help.producthunt.com/en/articles/17734355-3-set-your-goals-and-pick-your-launch-date).
- **Rules:** "Never ask for upvotes." "Don't pay for upvotes or comments." "Don't use fake or extra accounts." Breaking them "can get your launch removed and your account banned" (https://help.producthunt.com/en/articles/17734384-5-how-to-promote-your-launch-and-what-to-avoid). "Communities you've never posted in before are not the place to drop a link" (same page).
- **Not verified:** whether a launch is free, account-age requirements, ranking changes in 2025-26 (blog claims only, ANECDOTE). The Community Guidelines and ToS returned 403.
- **Result time:** one day of traffic; the evidence on payers is in "Evidence on numbers".

### Free directories and indie launch sites
Their value is a small steady trickle and backlinks. Dofollow status is stated by the sites themselves for only a few; check a live listing's `rel` attribute before paying. All traffic figures are the sites' own claims. None was found closed.

| Site | Status 2026-11-13 | Cost | Source |
|---|---|---|---|
| Fazier | live | Basic $0 (needs an embed badge/backlink), Lite $29, Premium $49, Super $99-139, dofollow stated only for Super | https://fazier.com/submit |
| Turbo0 | live | Free tier (needs Ahrefs DR over 10 and a backlink to Turbo0), Basic $29.9, Pro $99.9 | https://turbo0.com/pricing |
| Uneed | live | Free queue, paid fast-track, Pro $149 once (free-tier terms from a summary) | https://uneed.best |
| MicroLaunch | live | Pro $39, Plus $79, Everywhere $149. Free launch not shown | https://microlaunch.net/premium |
| BetaList | live | Publishing seems to need a plan; boost $99/week or $199/month | https://betalist.com/submit |
| Tiny Startups | live | Tool listing GBP 69, hand-picked from GBP 199 | https://tinystartups.com/submit |
| DevHunt | live | Submission price not shown; ads $99-199/week | https://devhunt.org |
| SaaSHub | live | Price not stated; approval process, no free subdomains | https://saashub.com/services/submit |
| AlternativeTo | live | Describes itself as free | https://alternativeto.net |
| Peerlist, Startup Fame, TAAFT, Toolify, Futurepedia | blocked or no price found | UNVERIFIED. Third-party summaries give $29 to $347 | check by hand |

Do not pay for any listing before the free ones have shown paying visitors.

### Search (classic SEO and AI-assistant citation)
- **Suits:** products solving a problem people type into a search box. The slowest channel and the one that keeps paying.
- **Google on AI text:** "Scaled content abuse is when many pages are generated for the primary purpose of manipulating search rankings and not helping users", including "Using generative AI tools or other similar tools to generate many pages without adding value for users" (https://developers.google.com/search/docs/essentials/spam-policies). AI-generated pages written for the product's real questions are allowed; bulk page generation is not.
- **Google on AI Overviews:** "You don't need to create new machine readable files, AI text files, markup, or Markdown to appear in Google Search (including its generative AI capabilities)", and it advises against creating llms.txt (https://developers.google.com/search/docs/fundamentals/ai-optimization-guide, updated 2026-07-10). So no llms.txt work for Google.
- **Other assistants:** OpenAI: sites opted out of OAI-SearchBot "will not be shown in ChatGPT search answers" (https://developers.openai.com/api/docs/bots). Perplexity: PerplexityBot is for search results, not model training (https://docs.perplexity.ai/guides/bots). Anthropic runs Claude-SearchBot and Claude-User (https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Practical rule: do not block these bots in robots.txt; there is no documented way to buy a citation.
- **Reach:** AI referrals are small. One 2026 roundup puts them at 0.2% to 1.08% of visits (vendor roundup, ANECDOTE: https://missiongrowth.io/blog/ai-referral-traffic-statistics). Treat AI citation as a side effect of useful, crawlable pages.
- **IndexNow:** "each engine makes its own decision about whether to index it"; Google is not a participant (https://indexnow.org/faq). Cheap to add for Bing.
- **Assets:** the landing page, a few pages answering the exact problem, honest comparison pages.
- **Result time:** 2-6 months (my estimate).

### App and extension stores
- **Suits:** mobile apps and browser extensions. Listing text is the store's search engine.
- **Rules:** Apple 2.3.7: "don't try to pack any of your metadata with trademarked terms, popular app names, pricing information, or other irrelevant phrases just to game the system" (https://developer.apple.com/app-store/review/guidelines/). Apple 5.6.1 allows expelling developers who "manipulate reviews, inflate your chart rankings with paid, incentivized, filtered, or fake feedback" (same page). Chrome: keep a keyword "under 5" times, incentives for installs "not allowed", and reviewing your own extension "may be interpreted as an attempt to manipulate" placement (https://developer.chrome.com/docs/webstore/program-policies/spam-faq). Google Play: "Don't use repetitive keywords or deceptive claims" (https://support.google.com/googleplay/android-developer/answer/9898842).
- **Gate:** personal Google Play accounts created after 13 Nov 2023 "must run a closed test for their app with a minimum of 12 testers who have been opted in continuously for at least 14 days" (https://support.google.com/googleplay/android-developer/answer/14151465). Plan 14 days before a launch.
- **Fees:** Apple Developer Program $99 a year (US page, EUR not checked: https://developer.apple.com/programs/); Google Play US$25 once (https://support.google.com/googleplay/android-developer/answer/6112435); the Chrome fee amount was not stated on official pages (UNVERIFIED).
- **Levers:** Apple allows up to 70 custom product pages and tests of three alternate treatments (https://developer.apple.com/app-store/custom-product-pages/, https://developer.apple.com/app-store/product-page-optimization/). Use them to give each channel its own landing page and count its payers.
- **Do not:** ask for ratings in exchange for anything, or ask friends to rate.

### Build-in-public social and short video
- **X:** useful for a developer audience already followed; weak for a cold account. Rules and API in the automation table.
- **LinkedIn:** suits B2B tools. The builder posts personally. No reach claim can be sourced from LinkedIn itself (ANECDOTE).
- **Bluesky, Threads, Mastodon:** small developer audiences. Bluesky guidelines: "Do not post undisclosed commercial content, sponsored material, or advertising" and "Do not artificially manipulate features or social signals to gain unearned reach" (https://bsky.social/about/support/community-guidelines). Mastodon's bot flag shows "that your profile may perform automated actions, or might not be monitored by a human" (https://docs.joinmastodon.org/user/profile/).
- **Short video (YouTube Shorts, TikTok, Reels):** needs a demo that works without sound. The only hard 2026 number found: one solo iOS developer's log, about 250 views per video and 11 downloads in 10 days (ANECDOTE, search summary of https://www.indiehackers.com/post/day-10-11-downloads-2-000-tiktok-views-and-the-mistake-that-killed-my-us-conversions-1dcfbbeff5; page not fetched). Vendor claims of devlog reach collapse and 0.5% conversion are unsourced. Plan for views, not installs.
- **Disclosure:** YouTube requires disclosing realistic AI-generated or altered content (https://support.google.com/youtube/answer/14328491). TikTok requires labelling AI-generated content with realistic scenes or people; "Unlabeled content may be removed, restricted, or labeled" (https://www.tiktok.com/community-guidelines/en/integrity-authenticity). Meta requires its label for photorealistic AI video and "may apply penalties" (https://about.fb.com/news/2024/02/labeling-ai-generated-images-on-facebook-instagram-and-threads/). Screen recordings of the real product do not need labels; a generated voice-over or avatar may.
- **Links:** Instagram captions are not tappable and TikTok bio links need follower thresholds, from vendor guides only (ANECDOTE). Check the account before planning link traffic.
- **YouTube spam:** "Using automated tools or AI to churn out high volumes of similar content with minimal changes" counts as spam (https://support.google.com/youtube/answer/2801973). Ten near-identical Shorts a day is the pattern to avoid.

### Newsletters and curators
- **TLDR:** only paid sponsorship found (https://advertise.tldr.tech/sponsorship-opportunities).
- **Console.dev:** email submission invited: "Email hello@console.dev with the details and we'll happily take a look" (summary: https://console.dev/selection-criteria). No sponsored reviews.
- **Changelog News:** free sign-in submission, "if your fellow devs will find it interesting, submit it" (https://changelog.com/news/submit). Commercial products are routed to sponsorship.
- **Hacker Newsletter** picks from the HN front page (https://hackernewsletter.com/); no submission route, so Show HN is the route.
- Product Hunt, Indie Hackers and Ben's Bites newsletters: no submission terms found, UNVERIFIED. A fetched Ben's Bites page carried text aimed at AI agents; it was ignored.
- **Pitch:** two sentences on what is new, a link, no attachment. One per curator per launch.

### dev.to, Lobsters, Indie Hackers
- **dev.to:** AI-assisted articles are allowed if disclosed, but the 2022 AI guidelines say not to "Promote any business, program, or course (including your own)" and not to "use bots or AI to generate comments on posts" (https://dev.to/devteam/guidelines-for-ai-assisted-articles-on-dev-17n6, extracted, dated 2022, no 2026 revision seen). Terms: content "is not designed primarily for the purposes of promotion or creating backlinks" (https://dev.to/terms). Write a technical how-it-works article with the product as the example, not an announcement.
- **Lobsters:** invitation-only in practice. "As a rule of thumb, self-promo should be less than a quarter of one's stories and comments in the last year. New users ... are not allowed to submit self-promo." (https://lobste.rs/about). UTM parameters are stripped and analytics domains banned, so count its traffic by a dedicated path. Not available to a new account.
- **Indie Hackers:** rules pages returned 403: UNVERIFIED. Treat as a community that expects progress posts, not ads.

### Russian-speaking channels (optional)
Only worth it if the product serves that audience.
- **Habr:** «Не используйте Хабр как площадку для продвижения своих (и чужих) проектов» (do not use Habr to promote your own or others' projects); promotional posts only in company blogs or once in the "Я пиарюсь" hub. Texts "частично или полностью сгенерированные нейросетями или написанные и отредактированные при помощи нейросетей" (partly or fully generated or edited by neural networks) should not be posted. App developers may link their store page (https://habr.com/ru/docs/help/rules/). Write by hand, as a technical story.
- **vc.ru:** «Посты, продвигающие коммерческие сервисы, услуги или ссылки ... на vc.ru запрещены» (posts promoting commercial services or links are banned); links to your own resources are tolerated when they serve readers (https://vc.ru/rules). No AI-text rule on that page.
- **Telegram:** a bot with the `can_post_messages` right can post to a channel it administers (https://core.telegram.org/bots/api); keep to about one message per second per chat (https://core.telegram.org/bots/faq). ToS bans using the service "to send spam or scam users" (https://telegram.org/tos/?lang=en). Posting in your own channel is fine; posting in other people's chats is a human, case-by-case matter.

## Automation limits

Repo rule: nothing is posted without the owner's OK for that specific post. The agent prepares a draft; the owner posts. The table says where the platform also forbids or penalises automation, and where the owner should rewrite the draft in their own words.

| Platform | Official API posting | Platform position on automation and AI text | Agent may |
|---|---|---|---|
| Hacker News | No write API; read-only Firebase API (https://github.com/HackerNews/API) | Bans generated and AI-edited text and automated posting (quotes above) | Notes and a fact sheet only. The owner writes the post and comments |
| Reddit | Approval now required, source is a mirror of an admin comment, UNVERIFIED | Current rules not reachable, UNVERIFIED. Subreddit bans on AI posts reported | Draft. The owner posts by hand. No comment automation |
| Product Hunt | API "must not be used for commercial purposes", write scope on request (https://api.producthunt.com/v2/docs) | Fake or paid engagement banned | Draft gallery text. The owner submits |
| Indie Hackers, directories, stores | Forms, no API found | Review manipulation banned in stores | Fill a spreadsheet of field values. The owner submits |
| X | Yes, pay-per-use (https://docs.x.com/x-api/getting-started/pricing). Per-user cap 100 posts per 15 min (https://docs.x.com/x-api/fundamentals/rate-limits) | "Enable the 'Automated' profile label"; "Deploying AI-generated replies without approval is a violation, even if the content itself is helpful."; "No identical cross-posting." (https://docs.x.com/developer-guidelines) | Schedule approved original posts. Replies stay manual |
| LinkedIn | Posts API exists, member-posting approval not established (https://learn.microsoft.com/linkedin/marketing/community-management/shares/posts-api) | "we don't permit the use of any third party software, including 'crawlers', bots ... that scrape, modify the appearance of, or automate activity" (https://www.linkedin.com/help/linkedin/answer/a1341387). User Agreement 8.2 bans bots that "create, comment on, like, share" posts (https://www.linkedin.com/legal/user-agreement) | Draft only. The owner posts by hand |
| Bluesky | Open AT Protocol; the bot guide did not load, UNVERIFIED | Guidelines ban spam and artificial signals (quotes above); no AI rule | Draft. Posting via API needs a separate OK per post |
| Threads | Yes; `threads_content_publish`, 250 posts per 24 h, 500 characters (https://developers.facebook.com/docs/threads/posts) | Meta AI-label rules | Schedule approved posts |
| Mastodon | Yes (protocol), norms unverified | Use the bot flag if unattended | Draft |
| Instagram | Professional accounts only; limit 100 posts per 24 h, a nearby section says 50 (https://developers.facebook.com/docs/instagram-platform/content-publishing) | Meta AI-label rules | Schedule approved Reels |
| YouTube | `videos.insert`; default 100 inserts a day; uploads from unverified API projects created after 28 July 2020 "will be restricted to private viewing mode" until audited (https://developers.google.com/youtube/v3/revision_history, https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits) | Bans mass-produced, repetitive content; AI disclosure (links above) | Upload as private, the owner publishes |
| TikTok | Content Posting API: "All content posted by unaudited clients will be restricted to private viewing mode" (https://developers.tiktok.com/doc/content-posting-api-reference-direct-post) | "We strictly prohibit automation tools, scripts, or other tricks designed to bypass our systems"; AI labels (link above) | Draft. The owner posts from the app |
| dev.to | `POST /api/articles` exists (https://developers.forem.com/api/v1); a rule on automated publishing was not found | AI articles need disclosure; no AI comments (2022 guidelines) | Draft with disclosure line. The owner posts |
| Lobsters | none found | Spam flag cites "content that is created without meaningful human authorship" (extracted from https://lobste.rs/about) | Nothing |
| Discord | Bot accounts only | "Do not use self-bots or user-bots." "Do not send unsolicited bulk messages" (https://discord.com/guidelines) | Nothing in other people's servers |
| Slack communities | none | Per-community. Kubernetes bans promotion anywhere (https://www.k8s.dev/docs/comms/slack/); dbt confines it to vendor channels (https://docs.getdbt.com/community/resources/community-rules-of-the-road.md) | Nothing |
| Habr, vc.ru | none | Habr bans AI-generated and AI-edited texts | Outline only. The owner writes by hand |
| Telegram (own channel) | Bot API | ToS bans spam | Post to own channel after OK |

Channels that forbid or penalise automation or AI text outright: Hacker News, LinkedIn, Habr, Discord (self-bots), TikTok (circumvention tools), X (unapproved AI replies). Reddit, Lobsters and Indie Hackers are unresolved at primary level, so treat them as hand-posted. Even where an API works, the repo's per-post OK still applies and the account is the owner's.

## Evidence on numbers

Everything here is self-reported and unaudited. Use ranges to set expectations, never targets.

- Product Hunt compilation of 7 founder reports (year not shown on page): BrandingStudio.ai #6, 400+ sign-ups, 1 payer; Roly AI #13, 323 visitors, 26 sign-ups, 0 payers; Buttondown, about 30,000 visitors, about 500 sign-ups, about 10 payers (front page of both Product Hunt and HN); Reply.io about 10,000 visitors, 600 sign-ups, about 60 payers (a secondary compilation) (https://dev.to/startupcafe/product-hunt-launches-look-impressive-but-do-they-bring-paying-customers-239l). Read: thousands of visits can end in single-digit payers.
- Show HN: a front-page postmortem reported about 500 unique visitors and no direct conversions; one 2024 post reported 3.5% registration conversion; both found by search summary, page fetch blocked (https://www.indiehackers.com/post/front-page-of-hn-the-full-postmortem-traffic-lessons-surprises-cbe9e0a7f6). "92% of traffic comes in the first 48 hours" is a vendor claim (ANECDOTE).
- First-100-users write-ups: one reports a Reddit-first launch with 89 installs in 48 hours (single case: https://dev.to/extensionbooster/how-id-get-an-indie-apps-first-100-users-without-spending-a-cent-on-ads-4lni, summary only). A share-of-signups table (Reddit 34%, directories 12%) has no source or sample size and is not used (https://productwatch.io/blogs/how-indie-hackers-are-getting-their-first-100-users-in-2026). Several "first 100 users" pages sell directory submissions.
- What no source established: any benchmark for sign-ups to paid by channel, downloads per short video, or the effect of AI citation on a small site.

## Default four-week launch sequence

Assumes the product works, payments are audited (`pre-payment-checklist.md`) and a landing page exists. Every link carries a channel tag, or a channel-specific path where parameters get stripped (Lobsters strips `utm_`). Every step ends with a row in `distribution-log.md`.

| When | Step | What goes out | Measure afterwards |
|---|---|---|---|
| Week 0, days -7 to -1 | Prepare | Analytics with user id and the active event (see `metrics.md`). Landing page that states the one problem and works without sign-up. One fact sheet: what it does, who for, what is unfinished, price, one number or story. 3 screenshots, one 30-second demo clip. Google Play: closed test already running 14 days. Read the target subreddit sidebars. Join the communities and answer questions for a week before posting | Baseline visitors per day |
| Day 1 (Tue-Thu) | Show HN (if developer-facing) | Title and first comment written by the owner from the fact sheet. The owner stays online for replies | Visitors, sign-ups, payers by tag after 7 days |
| Day 2-3 | Niche subreddit 1 | Post written for that subreddit's rules, not the HN text. One subreddit per post, days apart | Same |
| Day 4-7 | Free directories | Fazier Basic, Turbo0 free tier, AlternativeTo; read each `rel` attribute | Referral visits, backlink status in 7 days |
| Week 2, day 8-10 | Own-site content | One useful page answering the product's core search question; submit sitemap, add IndexNow | Impressions and clicks in search console after 28 days |
| Week 2, day 10-12 | Product Hunt (scheduled up to 30 days ahead) | Gallery and tagline rewritten for browsers, using what HN and Reddit comments showed confused people. Maker comment. No requests for upvotes | Visitors, sign-ups, payers by tag |
| Week 3 | Technical write-up | dev.to article (with disclosure) or Habr in Russian if it applies; one newsletter pitch to Console.dev or Changelog | Same |
| Week 3 | Social and video (if the product has a visual demo) | 3 clips of different angles, not one clip re-cut ten times. One social post per day for build-in-public. Store keyword and screenshot update | Views as diagnostic only; payers by tag |
| Week 4 | Review | Compute per channel: visitors, sign-ups, new paying customers, sign-up-to-paid ratio, share of all payers. Drop channels with zero payers after 2 tries. Pick 2 to continue | Update `<worktree>/metrics.md` and the log |

Adapt, never cross-post unchanged: HN gets a plain technical account, Reddit gets the answer to that community's problem and the rules it sets, Product Hunt gets a visual one-line pitch, social gets one fact per post. X forbids identical cross-posting and several communities remove copied text.

How each step is judged: by new paying customers and the sign-up-to-paid ratio it produced, per `metrics.md`. The conversion thresholds in that file apply to visitor-to-paid only; sign-up-to-paid is a diagnostic. A channel with 200 sign-ups and no payers is not a success, and a channel with 40 visitors and 2 payers is. At this volume read raw counts, not percentages.

### Ongoing loop after launch (about 2 hours a week)

1. Search Reddit, HN and forums for the problem the product solves; list 3 threads a week where an honest answer helps. The agent finds and drafts; the owner answers by hand and mentions the product only where it is relevant and disclosed.
2. One page or post a month answering a question users actually asked support.
3. Refresh the store listing screenshots when a feature ships; relaunch on Product Hunt only for a major update (their help page allows relaunches).
4. Every 4 weeks fill the metrics row and decide: keep, change, or drop each channel.
5. Keep the 10% rule: most of the owner's posting in a community should not link to their own product.

## Per-project record: `<worktree>/distribution-log.md`

One row per post or listing, written by the agent when the owner confirms it is live. The result column is filled 7 days later with raw counts; leave "n/a" where a number cannot be counted.

```markdown
# <projectName>: distribution log
Tag scheme: <e.g. ?utm_source=<channel>&utm_campaign=<launch-id>, or /<channel> path where tags are stripped>

| Date | Channel | What was posted | Link | Draft approved by the owner (date) | Result after 7 days |
|---|---|---|---|---|---|
| 2026-11-20 | Show HN | Title: "<title>". First comment: <one-line summary> | <url> | 2026-11-19 | Visitors 0, sign-ups 0, new paying 0, sign-up-to-paid n/a. Notes: <comments, objections, removal> |

Rules for this file:
- One row per post, listing or video. A removal or ban is also a row, with the reason.
- Result counts come from analytics and the payment provider by tag. Views, likes and upvotes go in Notes only.
- At the end of each month, copy new paying customers per channel into `metrics.md` Notes.
```

## Open gaps (not verified, do not rely on)

- Reddit: the current Reddit Rules, Responsible Builder Policy, Data API terms and any subreddit's rules (fetch blocked). A human should read them in a browser before the first Reddit post.
- Indie Hackers guidelines; Product Hunt Community Guidelines, ToS and whether launching is free; Peerlist, TAAFT, Toolify, Startup Fame, Futurepedia listing terms.
- Current Google Play ratings-manipulation wording; Chrome Web Store registration fee; LinkedIn's product and approval route for posting; Bluesky's official bot guide; X Help-centre automation pages; Habr and vc.ru AI rules as applied (vc.ru page has none); whether vc.ru posting is free.
- Any 2026 number for sign-up-to-paid by channel. The numbers above are founder anecdotes.
