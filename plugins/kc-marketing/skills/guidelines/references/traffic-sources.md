# Paid traffic sources: a starting map

This file is the repo's starting map of paid traffic channels. A session uses it to propose where a project should spend first. It is a map, not a verdict: nothing here authorises spending.

Source posts (channel "Pet projects", Telegram; fetched 2026-11-13):
- Meta: https://t.me/your_pet_project/687 (2026-07-20), the first post of the series.
- Google: https://t.me/your_pet_project/692 (2026-07-30).
- Second tier (the starting post): https://t.me/your_pet_project/787 (2026-10-27).
- Used for the test rules: https://t.me/your_pet_project/762 (2026-10-02, judge a new ad by spend, not by days) and https://t.me/your_pet_project/745 (2026-09-17, cheap paid trial as a way to feed the algorithm).
- Unpaid channels, left out here: https://t.me/your_pet_project/784 (2026-10-22).

The posts' author sells a course; figures are his unless a source is given. Platform facts below were read from official pages on 2026-11-13. "Not verified" means the page was unreachable (login, 403, Cloudflare) or did not state it; a search snippet alone is never counted. Figures change: recheck the linked page before spending.

## 1. The model

- Every paid channel is an auction. Price per click or install is set by who else bids on the same audience, so it follows competition and the platform's ability to find buyers.
- Tier 1 (Meta, Google): the largest volumes, the best algorithms, the highest prices, crowded by big brands running ROAS campaigns (posts 687, 787). Post 687 says Meta has been the most expensive source since November 2025.
- Tier 2 (TikTok, Performance Max, Yandex network, in-app networks, Microsoft, Reddit): less crowded, so a budget of a few hundred dollars is not last in the queue (post 787).
- What you trade for the cheaper click (post 787): weaker algorithms, little data on your niche, junk placements and bots that you cut out by hand. Nobody thinks for you.
- Search captures demand that already exists; social and in-app feeds create it and need a creative that stops the scroll (posts 784, 762).

## 2. Channel table

Status marks on the post's figures: confirmed, different value, not found, post only (not checked). Sources in section 4.

| Channel | Inventory | Suits | Bad for | Hands-on work | Post's figures |
|---|---|---|---|---|---|
| Meta (tier 1) | Facebook, Instagram feeds, Stories, Reels | Almost anything, narrow audiences, B2B tests, first 10 payers | Cheap volume in the US; EU/other regions case by case | Creative testing; post says only ROAS campaigns work now | "Most expensive since Nov 2025": post only. Learns daily: post only |
| Google Search | Text ads on search results | Existing demand, B2B and consumer web | New categories nobody searches for | Keyword and negative lists; ignore built-in recommendations | Min budget $1000, better $3000; 3 weeks to learn: post only (docs differ, section 3) |
| Google Performance Max (tier 2 per post) | YouTube, Gmail, Display, Discover, Search in one campaign | Consumer web with some conversion data | Tiny budgets, strict placement control | Check where money goes; account-level exclusions; weeks of learning | Same $1000 / 3 weeks (post only); Google ad revenue $295B: post only |
| TikTok Ads | In-feed vertical video | Consumer web and mobile apps, impulse products | B2B, narrow niches | Native-looking video, many creatives | CPM $13.3 vs Meta $14.2: confirmed. CAC US $32 vs $40: different value, US not found |
| Yandex network (RSYA) | Sites and apps serving Direct ads | Russian-speaking markets | Anything outside them; see section 5 | Clean junk sites every few days | No figures in post |
| In-app networks (AppLovin, Unity, Mintegral, Moloco, Liftoff) | Ads inside mobile games and apps | Mobile apps, simple consumer products | B2B, narrow niches, web-only products | Source-app blocklists, MMP set-up | AppLovin and Mintegral catching up with Google and Apple: confirmed for the 2025 edition |
| Microsoft Ads | Bing search, partner network | B2B, older desktop audience, cheap search | Young mobile audience | Import from Google, then trim | Cheaper than Google, "imports in a couple of clicks": post only (import confirmed in docs) |
| Reddit Ads | Feed and sidebar, targeting by community | Niches that live in subreddits | Audiences that dislike ads; no strong algorithm | Pick communities, tame comments | "Cheap click": post only |

## 3. Channels in detail

Each block: the post's notes, then what a session needs. Assets this repo makes: landing page, static ad creative, short video.

### Meta (Facebook, Instagram)
- Post 687: huge volumes, best fraud filtering ("never saw junk traffic"), solvent audience, daily learning loop, can reach very narrow avatars (a hard B2B SaaS test in two weeks, first 10 payers for a consumer app). Downside: priciest since Nov 2025; the US is overheated by venture money; pixel tricks no longer work.
- Minimum spend: no dollar floor on https://www.facebook.com/business/help/203183363050448 ("Minimum budgets may vary by country and objective"); with a cost-per-result goal "your daily budget should be at least 5 times the amount of your cost per result goal". Learning: "about 50 results in the week after the ad set's last significant edit" (https://www.facebook.com/business/help/112167992830700).
- Assets: Stories/Reels 9:16, recommended 1080 x 1920, minimum 600 x 1067 (https://www.facebook.com/business/help/2222978001316177). Feed image 4:5 at 1440 x 1800, min width 600 (Ads Guide, https://www.facebook.com/business/ads-guide/update/image; read through a search excerpt). Video length limits: not verified (two Meta pages conflict).
- Tracking: Pixel plus Conversions API, deduplicated by event id (https://developers.facebook.com/documentation/ads-commerce/conversions-api/deduplicate-pixel-and-server-events). EU consent: section 5.
- API and MCP: Marketing API (https://developers.facebook.com/documentation/ads-commerce/marketing-api, linked from the MCP page, not opened). Official ads MCP server: "Create and edit ads, ad sets, and campaigns" (https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview, updated 2026-07-14); release status not verified.

### Google Search, Performance Max, App campaigns
- Post 692: Google earned about $295B on ads last year (not checked). Many ad types work differently. Author's tests: search, App campaigns, PMax, each with good and wasted campaigns. Notes: minimum $1000 to launch, $3000 desirable; three weeks of learning, judge nothing earlier; built-in recommendations push you to spend more, ignore them; an account can be banned without explanation, so the first launch may stall on moderation, not creative; Google does not demand polished creative. Verdict: hard but there is no alternative.
- Post 787 on PMax: cheaper than search, the account decides where money goes, check the placements, learns for weeks.
- Docs differ from the post: no minimum daily budget is stated (https://support.google.com/google-ads/answer/2375454); "Learning status never lasts more than 7 days" (https://support.google.com/google-ads/answer/13020501). Treat the post's $1000 and three weeks as the author's experience.
- Assets (https://support.google.com/google-ads/answer/14528220): PMax requires 1.91:1 images (1200 x 628, min 600 x 314) and 1:1 (1200 x 1200); video 9:16 is 10-60 seconds; headlines 3-15 and descriptions 2-5. The page contradicts itself on video counts. Search needs text only: headline 30 and description 90 characters (https://support.google.com/google-ads/answer/7684791). App campaigns: text required, images optional (4:5 at 1200 x 1500), 9:16 video 10-60 s (https://support.google.com/google-ads/answer/17091671).
- Tracking: Google tag; in the EEA consent signals must reach Google (https://support.google.com/google-ads/answer/13695607); apps use Firebase or a third-party provider (https://support.google.com/google-ads/answer/6100665). Enhanced conversions requirements: not verified.
- Placement control: PMax exclusions are set at account level (https://support.google.com/google-ads/answer/7331110).
- API and MCP: Google Ads API; official MCP server is "Read and partial mutate" (assets, video uploads, labels) or configurable read-only; status not stated (https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server).

### TikTok Ads
- Post 787: impressions cost about as much as Meta, the paying user comes out cheaper (figures in section 4).
- Minimum spend: campaign daily and total budgets "must exceed 50 USD", ad group daily "must exceed 20 USD" (https://ads.tiktok.com/help/article/about-daily-budgets?lang=en). Top-up minimum: not verified.
- Assets: vertical 9:16, at least 540 x 960, up to 500 MB, up to 10 minutes (https://ads.tiktok.com/help/article/video-ads-specifications?lang=en); app bundle ads 5-60 s, 21-30 s recommended. Spark Ads promote an existing post with no spec limits (https://ads.tiktok.com/resources/help/article/spark-ads). Static image and text specs: not verified.
- Tracking: Pixel and Events API: not verified. Apps: AppsFlyer, Adjust, Branch, Singular, Kochava listed (https://ads.tiktok.com/resources/help/article/tiktok-ads-manager-supported-3rd-party-measurement).
- API and MCP: Marketing API not opened. Official MCP: can "create campaigns", "adjust budgets", "pause ad group", no read-only mode stated (https://ads.tiktok.com/resources/help/article/about-tiktok-for-business-mcp-server?lang=en).

### Yandex network (RSYA)
- Post 787: much cheaper than search; many junk sites to clean by hand every few days.
- Minimums conflict: weekly budget RUB 300 (https://yandex.com/support/direct/en/strategies/week-budget); minimum payment 300 RUB excl. VAT (https://yandex.ru/support/direct/ru/payments/faq) versus 1000 RUB (https://yandex.com/adv/edu/direct/direct-start/paying-for-and-launching-your-ad-campaign).
- Assets: title 56 and text 81 characters; image at least 450 px a side; video 5-60 s, 100 MB (https://yandex.com/support/direct/en/moderation/technical-restrictions). 9:16: not verified.
- Blocking: up to 1000 domains for banners, 100 for video (https://yandex.com/support/direct/en/campaigns/blocked-sites). Tracking: Yandex Metrica; apps via AppMetrica, AppsFlyer, Adjust. API: Direct API (JSON, SOAP). MCP: none found.
- Account eligibility: section 5.

### In-app networks (AppLovin, Unity, Mintegral, Moloco, Liftoff)
- Post 787: ads inside mobile games and apps. Fits mobile apps and simple consumer products; useless for B2B and narrow avatars. All five are app-install networks; web-only support is not verified for any.
- AppLovin: budget guidance "at least 15-20 conversions per day" and no dollar figure (https://applovin.com/en/resources/setting-up-campaign-apps). Video 9:16, up to 60 s, 1 GB; end card 9:16 min 270 x 480; playable 5 MB single HTML (https://support.applovin.com/en/app-discovery/creatives/best-practices-and-guidelines/). Campaign API writes campaigns and creative sets; MCP read and write but "Limited beta... whitelist-only" (https://support.applovin.com/en/growth/promoting-your-websites/api/applovin-mcp).
- Unity: video 9:16 or 16:9, at most 60 s, MP4 up to 100 MB, end card required; playable under 5 MB (https://docs.unity.com/en-us/user-acquisition/creatives/specifications/video). Retention, Payer and Level Complete optimisation require Adjust, AppsFlyer or Singular (https://docs.unity.com/en-us/user-acquisition/partner-integration/integration-fundamentals). Minimums, API, MCP: not verified.
- Mintegral: video 1080 x 1920 or 1920 x 1080, 6-60 s recommended, up to 120 s; image 1200 x 628; playable 5 MB (https://helpcenter.mintegral.com/en/docs/asset-specs). Blocklists at offer, sub-source, account level (https://helpcenter.mintegral.com/en/docs/blacklist). Minimum deposit, API, MCP: not verified.
- Moloco: minimum $300 per day seen only in snippets: not verified. Its MCP is documentation search only (https://mcm-docs.moloco.com/docs/mcp). Creative specs: not verified.
- Liftoff: a $5,000 prepayment for self-serve is a four-year-old snippet: not verified. Creative specs, API access (via account manager), MCP: not verified.
- Measurement partner: AppsFlyer, Adjust, Singular are the common ones. Whether one is mandatory, and SKAdNetwork / AdAttributionKit handling: not verified for any of the five.

### Microsoft Ads
- Post 787: Bing search, existing demand, less competition, older audience on desktop, plus for B2B; Google campaigns import in a couple of clicks.
- Import is documented (https://learn.microsoft.com/en-us/advertising/guides/google-ads-import?view=bingads-13). Minimum budget, audience and device facts: not verified.
- Assets: text only for search: headlines 30, descriptions 90 characters, 3-15 headlines, 2-4 descriptions (https://learn.microsoft.com/en-us/advertising/campaign-management-service/responsivesearchad?view=bingads-13). Tracking: UET tag (https://about.ads.microsoft.com/en-au/solutions/tools/conversion-tracking).
- API and MCP: Campaign Management API; the official MCP server is read-only: "The tools never modify account data." (https://learn.microsoft.com/en-us/advertising/guides/mcp-tools?view=bingads-13).

### Reddit Ads
- Post 787: targeting by subreddit gives ready interest segments that take weeks to build on Meta; cheap click, no strong algorithm, redditors dislike ads.
- Minimum: "Budgets and Bidding" states none (https://business.reddithelp.com/articles/Knowledge/How-much-do-Reddit-Ads-cost); a $5-per-day floor is not verified.
- Assets: feed card image 1:1 1080 x 1080, 4:5 1080 x 1350, 16:9 1920 x 1080; 9:16 only for the desktop sidebar; video 2 s to 15 min, 5-30 s recommended (https://business.reddithelp.com/articles/Knowledge/Reddit-Ad-Unit-Specifications, .../video-ad-specifications). Two pages disagree on mobile sizes.
- Tracking: Pixel plus Conversions API; deduplication required when both are used (https://business.reddithelp.com/articles/Knowledge/Conversions-API). Targeting: interests, communities, keywords. API scope and MCP: not verified, none found.

## 4. Verification of the post's numbers

Triple Whale's own page blocks automated fetching (403), so its pages were read through Internet Archive copies.

| Post's claim | Status | Evidence |
|---|---|---|
| TikTok CPM $13.3 vs Meta $14.2, "about 7%" | Confirmed | Triple Whale, 1 Jan-31 Dec 2025: TikTok $13.26 (https://web.archive.org/web/20260412160545/https://www.triplewhale.com/blog/tiktok-benchmarks), Meta $14.19 (https://web.archive.org/web/20260412id_/https://www.triplewhale.com/blog/facebook-ads-benchmarks). Gap is 6.6%. |
| Source "Triple Whale 2025" linked to Influee | Confirmed, secondary link | The Influee article (https://influee.co/blog/tiktok-ads-benchmarks, dated 2026-07-22) repeats Triple Whale's 2025 data. The primary page is the Triple Whale one above. |
| TikTok CAC $32 | Different value | Triple Whale reports median CPA $32.74, not CAC; it is a global median of brands on its platform (ecommerce purchases) with no US filter. |
| Meta CAC $40, same region | Different value | Triple Whale median CPA $38.19, 2025, same sample. No US-only $40 found in either page or in Influee's article. |
| "US" as the region | Not found | None of the three pages states a country. |
| Newer data | Note | The Triple Whale pages now cover Aug 2025-Jul 2026: TikTok CPM $4.08, CPA $17.07 (https://web.archive.org/web/20261111043115/https://www.triplewhale.com/blog/tiktok-benchmarks); Meta CPM $15.06, CPA $38.99 (https://web.archive.org/web/2026/https://www.triplewhale.com/blog/facebook-ads-benchmarks). Methodology and sample changed; do not mix windows. |
| AppLovin and Mintegral catching up with Google and Apple in the AppsFlyer Performance Index | Confirmed for the 2025 edition | Press release 2025-12-03: "AppLovin strengthened its presence across both iOS and Android gaming, Mintegral advanced meaningfully across Android categories" while Google Ads and Apple Ads held #1 (https://www.appsflyer.com/company/newsroom/pr/performance-index-2025/). The live page (https://www.appsflyer.com/resources/reports/performance-index/) now shows the 2026 edition: Apple Ads and AppLovin lead iOS, Google dominates Android; Mintegral is not mentioned there and no catch-up claim is made. |

These are DTC ecommerce and mobile-game benchmarks. They say little about a small SaaS; do not use them as targets.

## 5. Fit for the advertiser's situation

Constraints, not reasons to skip a channel. The owner's legal form, country and test budget come from the card or the owner; the figures below are an example:
- **Budget:** for example a few hundred dollars per test. TikTok requires campaign budgets above $50 per day, so $300 buys about six days. The post puts Google at $1000 minimum. Several in-app minimums are unverified. A test budget must at least cover the documented minimum for enough days to leave the learning phase.
- **Yandex network, needs owner decision.** It targets Russian-speaking audiences and Yandex is a Russian company. Official pages show: registration country fixes residency and non-resident documents are needed for countries other than Russia, Kazakhstan and Belarus; wire in EUR/USD and non-Russian Visa/Mastercard are listed as payment methods (https://yandex.com/support/direct/en/payments/payment-methods); check whether the advertiser's country is named there. Yandex's general advertising terms, clause 16 (published 2023-01-10, https://yandex.com/legal/general_adv_rules_ch/index.html), bar services to Russia and to customers located in sanctioned countries. Not established: whether the advertiser, in its legal form and country, can open and fund an account today, which Yandex entity contracts, and whether sanctions or tax rules affect paying it. Check with Yandex support and a tax or legal adviser before any step; no account was opened for this file.
- **Meta in Russia:** the post's note that Meta is a banned organisation in Russia is a statement about Russian law and does not restrict advertising on Meta from outside Russia.
- **Consent for pixels:** the EU ePrivacy rule on storing or reading information on a device needs consent unless strictly necessary. The EDPB says a tracking pixel counts as storage and the returned identifiers as access (Guidelines 2/2023, https://www.edpb.europa.eu/system/files/2024-10/edpb_guidelines_202302_technical_scope_art_53_eprivacydirective_v2_en_0.pdf). For an operator in Germany, for example, §25(1) TDDDG allows it "nur ... wenn der Endnutzer ... eingewilligt hat" (only if the user has consented; https://www.gesetze-im-internet.de/ttdsg/__25.html). So: a consent banner before Meta, TikTok, Reddit, Microsoft or Google tags fire. Google also requires consent signals for EEA traffic (https://support.google.com/google-ads/answer/13695607). Consent drops tracked conversions; expect under-counting.
- **Targeting limits:** under the Digital Services Act platforms may not serve ads profiled on special-category data (health, religion, orientation) and not to known minors (Art. 26(3), 28; EDPB Guidelines 3/2025, https://www.edpb.europa.eu/system/files/2026-09/edpb_guidelines_202503_interplay-dsa-gdpr_v2_en.pdf). It binds the platforms but limits how narrow a health or similar niche can be targeted.
- **Political-ad rules:** Regulation (EU) 2024/900 applies from 2025-10-10 (per secondary reports). Its definition targets messages meant to influence elections or regulatory processes; the Commission's guidance says purely commercial ads are not political by default (C(2025)6829). Meta and Google stopped political ads in the EU. It touches a product advertiser only if the ad takes a stance on a political issue.
- EUR-Lex was unreachable from the research machine, so the legal points rest on the EDPB, Commission, Google and German-law pages above, not on the regulation text; this is not legal advice.

## 6. How a session uses this file

1. Classify the product: B2B or consumer; web or mobile app; existing demand (people search for it) or a new category. Metrics are defined in `metrics.md`; read it first.
2. Pick one channel to test first, using the posts' own fit notes:
   - Existing demand, web: Google Search; Microsoft Search if B2B or desktop-heavy.
   - New category, consumer web: Meta or TikTok (creative-led). Narrow B2B: Meta, per post 687.
   - Mobile app: Meta, TikTok or Google App campaigns first; in-app networks only once an attribution partner is set up (post 787).
   - Niche that lives in communities: Reddit.
   - Yandex only after the owner decision in section 5.
   Write the one-line reason into `<worktree>/`.
3. Define the test before asking. Budget: at least the platform's documented minimum for the days needed (section 3), within what the owner allows. Tag every ad with a UTM so payers can be counted (`metrics.md`).
4. Stop rule (post 762: judge by spend, not by days): fix the spend cap and the target in advance. Judge on the cap: CAC against LTV30 using the payback check in `metrics.md`. At LTV30/CAC below 1 when the cap is reached, or with no payers, stop. Do not tune a working campaign on one bad day; read weekly numbers.
5. Ad-creative and landing-page needs come from the channel's block in section 3.
6. Spending money on ads always needs the owner's OK for that specific spend (`kc-marketing:marketer`, Safety). That includes each top-up and each increase; an OK for one test does not cover the next. Opening accounts and posting ads are also outward-facing and need an OK.
7. A channel's MCP server or API may be used for reading reports. Write access (creating campaigns, changing budgets) is the same spend decision and needs the same OK.

## 7. Not covered here

The posts are about paid channels. Left out, in the order the unpaid post (784) lists them:
- Search (SEO) and AI-answer visibility.
- Communities and forums (Reddit, chats, Hacker News and similar), friends and acquaintances.
- Directories and launch platforms (Product Hunt and similar), app stores and extension or plugin marketplaces, "alternatives" lists.
- Short-video organic (Reels, TikTok, Shorts, carousels).
- Newsletters, influencer and creator placements, email, partnerships.

## 8. Open items (not verified on 2026-11-13)

Close these from a browser with the vendor's help pages (no sign-up needed for most) before a session relies on them:
- Dollar minimums: Google (none stated), Meta (none stated), Microsoft, Reddit (the $5-per-day floor), TikTok top-up, Moloco ($300 per day, snippet only), Liftoff ($5,000 prepayment, four-year-old snippet), AppLovin, Unity, Mintegral.
- Whether any in-app network accepts web-only products, and whether an attribution partner and SKAdNetwork / AdAttributionKit set-up is mandatory.
- Tracking set-up pages: TikTok Pixel and Events API, Reddit pixel requirements, Google enhanced conversions.
- Release status of the Google, Meta and TikTok ad MCP servers (documented, status not stated); Microsoft MCP general availability.
- Creative specs for Liftoff, Moloco, TikTok static images, Reddit and Microsoft text ads, Yandex 9:16 video; Meta video length limits (two pages conflict).
- Yandex: which entity contracts with an advertiser in the advertiser's country, and the sanctions and tax position of paying it (section 5, needs owner decision).
- Platform help pages for Moloco, Liftoff and Triple Whale return 403 to automated fetches; the Triple Whale values above come from Internet Archive copies.
