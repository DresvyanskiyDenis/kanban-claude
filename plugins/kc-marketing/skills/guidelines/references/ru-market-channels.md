# Russian market: channels for a product, paid and unpaid

Reusable channel guide for promoting a product to Russian-speaking users in late 2026: routes inside Telegram and outside it, what each costs, how to start, how to attribute. It was built from research of 2026-11-14 for a generic Russian-language Telegram bot. Facts are not re-checked since then: prices, minimums and rules move, so re-read the linked page before spending. Spending, posting and opening accounts always need the owner's OK for that action (`kc-marketing:marketer`, Safety).

Read with: `traffic-sources.md` (Yandex network section and the stop rule), `organic-distribution.md` (Habr and vc.ru rules, automation limits), `metrics-telegram-bot.md` (funnel, start payloads), `creative-specs-telegram-ru.md` (limits and checklists), `telegram-bot-launch-checklist.md`.

Evidence marks. Telegram routes: A official Telegram page; B first-hand write-up by a practitioner; C agency, reseller or vendor (self-interested, results self-reported); D seen only in a search snippet. Other routes: Official, Vendor (= C), Anecdote (= B), Snippet only (= D). "Not verified" means it could not be confirmed; the reason is given. Where official pages were read through a summarising fetch tool, wording is a paraphrase unless quoted. Sources disagree in several places; the disagreement is stated, never silently resolved.

## Risk to check per project: Telegram in Russia

- Telegram is throttled and partly restricted in Russia in 2026. One overview of 2026-10-08 says "Официально не заблокирован, но замедляется" and that many people use it through VPN (https://ppc.world/articles/reklama-v-max-i-telegram-sravnivaem-vozmozhnosti-i-effektivnost/, vendor). That is the single source for the current state; the timeline items below are snippet only.
  - Throttling began January 2026 (https://www.themoscowtimes.com/2026/01/16/russia-begins-throttling-telegram-over-content-moderation-disputes-a91700).
  - Roskomnadzor confirmed new restrictions 2026-02-10 (https://novayagazeta.eu/articles/2026/02/10/rbk-roskomnadzor-nachal-zamedliat-telegram-v-rossii-news).
  - A 2026-11-08 item says full blocking is "possible at any moment" (https://techora.ru/news/polnaya-blokirovka-telegram-v-rossii-vozmozhna-2026-11-08, single source).
- Consequence: every click bought for a `t.me` link can end at a messenger that loads slowly or not at all for part of the audience. Advertisers are reported to move test budgets to MAX (state messenger); Yandex Direct and VK Ads both sell MAX placements (same ppc.world page). A MAX version of a bot was not researched. Audience figures for Telegram in Russia fell in 2026 (94 to 76 million users, June 2026, https://ppc.world/news/ohvaty-postov-vovlechennost-i-reklamnaya-aktivnost-v-telegram-bolshoe-issledovanie/amp/, snippet only).
- Planning note, not researched: the FAS is reported to apply no liability for Telegram and YouTube advertising until the end of 2026, sanctions expected from 2027 (https://elama.ru/blog/zapret-reklamy-v-telegram/, snippet only; also carrotquest, 25 Mar 2026). After 2026-12-31 the position may change; not verified. It bears on how long any paid Telegram route stays available to Russian advertisers.
- Per project: write down how much of the target audience reaches Telegram at all before buying anything for a Telegram product.

## Comparison table

Costs are as published on the cited date. "Fit" is the judgement for one example; redo it for another audience.

| Route | Minimum budget | How to start | Attribution | Fit (generic bot) | Evidence |
|---|---|---|---|---|---|
| Bot store front and Telegram search (name, @username, About, Description) | 0 | Edit fields in BotFather | `?start=` payload per source | High as a base layer; reach unproven; whether Telegram ranks on these fields is not verified | C/D |
| Bot catalogues (six free) | 0, about 15 minutes each | Submit a form | `cat_<name>` payload | Low-medium; no traffic figures | C/D |
| Telegram Ads, EUR cabinet via reseller (sponsored messages, bot placement, search ads) | EUR 250 entry; 250 + 20% commission + 22% VAT = about EUR 366 (eLama; promo rate below, to 30 Nov 2026); other resellers about EUR 500 | Account at a reseller (eLama, Click.ru, MTS Marketolog PRO) | Payload per ad; Telegram counts bot starts per ad | High; search ads and interest targeting exist; open: who may register | A rules, C costs |
| Telegram Ads, Stars cabinet | About 1,000 Stars (about USD 20 credit), practitioner estimate | "Buy Ads" on the bot's own Balance/Monetization screen | Same payload | Medium; only your own bot or channel can be advertised; bot must first hold Stars | A mechanism, B/C minimums |
| Telegram Ads, TON/Gram cabinet | About 20 Gram | ads.telegram.org self-serve | Same | Low; lists only, no geo or interests; one source says blocked from Russian IPs; delivery to users in Russia UNVERIFIED (14 Nov 2026) | A/C |
| Channel placements via exchanges (Telega.in, Pomogach.io, Epicstars, TeleTarget) | Niche channels 250-1,000 RUB per post; Telega.in no stated minimum per eLama (another source: 50,000 RUB) | Register as advertiser, filter by topic and ER, pay into escrow | Payload per channel; ask for pinned-for-24h | High when the channels are the audience | B/C |
| Direct purchase from a channel admin | 1,000-8,000 RUB per post in small channels | Write to the admin from channel info | Payload per channel | Medium-high; 5-15% cheaper than an exchange, no escrow | C |
| Telegram Suggested Posts | Set by Telegram config; not verified | DM the channel, suggest-post icon, offer Stars or TON | Payload | Medium; only channels that enabled it | A |
| Ads in other bots (Telega.in bot catalogue, mailings) | Per-bot minimum; test 4,000-5,000 RUB suggested | Pick bots in "Сервисы" | Payload per bot | Medium; cheap reach, quality varies | C |
| Chat-bot and mini-app networks (Barzha, Adsgram, TADS, SubGram) | USD 10 (Adsgram), 4,000-5,000 RUB per category (Barzha) | Network cabinet | Static link per creative | Low; games and reward-bot audience; SubGram sells channel subscribers, not bot starts | B/C |
| Cross-promotion with non-competing bots and channels | 0 | Swap mentions | Payload | Unproven | C |
| Yandex Direct (search, РСЯ, Мастер кампаний) | 300 RUB top-up; test 10-20k RUB (vendor guess) | Account; non-residents send documents, 3+ days | Metrika on a web page; only `?start=` reaches a bot | High (search shows intent); non-resident status and topic rules unclear | Official money and residency; anecdote results |
| VK Ads (VK Реклама) | 2,440 RUB incl. VAT (2,000 credited), vendor, 2026-02-15; test 10-20k RUB | Cabinet; individuals pay by Russian card or SBP | Pixel on a landing page; `?start=` | Medium; wide audience, weak intent | Vendor only |
| Habr | 0 | Account; hand-written text | Link click counts only; `?start=habr` | Medium (best anecdote, developer audience) | Anecdote |
| vc.ru | 0 | Account | `?start=vcru` | Medium-low (business, marketing audience) | Official rule, one anecdote |
| Pikabu | 0 | Account | `?start=` | Medium (life-story audience) | Anecdote |
| DTF, TenChat, Setka (hh.ru network), VK communities, Dzen | 0 (Dzen also paid, not verified) | Account | Native stats or none | DTF low (games); TenChat, Setka, VK medium on paper | Anecdote, snippet, not verified |
| YouTube, RuTube, VK Видео/Клипы | 0 | Account | Link in description (not verified) | Low-medium | Audience data conflicts |
| Bloggers, CPA networks, Avito ads | Not verified | n/a | n/a | Low; nothing usable found | No usable source |

## A. Inside Telegram

### 1. Bot store front and search (free base layer)

- Cost 0, about half a day. Put the main keyword and the segment first in the bot name, @username, About and Description; repeat the segment in `/start`, because mobile truncates names and users see only the bot name in search ads (https://elama.ru/blog/prodvizhenie-telegram-bota/, 27 Mar 2026, C; Sostav 281648 below).
- Whether Telegram ranks bots on those fields is not documented by Telegram; one forum thread disputes it. Not verified.
- This is also what Telegram moderators check, so it is a prerequisite for Telegram Ads. Field limits and checklist: `creative-specs-telegram-ru.md` Part A row 5 and Part D; launch items: `telegram-bot-launch-checklist.md`.
- Catalogues: six free ones are listed (Telegram.org.ru, StoreBot, TGStat, Telegram-store.com, TelegramChannels.me, RealTelegram; eLama, Mar 2026). No traffic figures for any. A separate TGStat bot section and free bot listing: not found (https://tgstat.ru, snippet only); the two research files disagreed on this, see "Where sources disagree".
- Cross-promotion: swap mentions with non-competing bots and channels; check partner audience quality first (eLama link above). Competitors in the same niche are unlikely partners (inference).

### 2. Telegram Ads (official)

Entry routes and who can use them
- Telegram does not publish a minimum campaign budget. Its getting-started page states only "The minimum CPM for a sponsored message is 0.1 Toncoin", a number that belongs to the TON cabinet (https://ads.telegram.org/getting-started, A). Direct contracts with Telegram need EUR 2 million, EUR 1 million of it a deposit (https://elama.ru/blog/1500-vmesto-3000-snizhen-minimalnyy-reklamnyy-byudzhet-na-telegram-ads/, 19 Oct 2025). Russian advertisers therefore use a reseller.
- Three cabinets: EUR (resellers, full targeting), Gram/TON (self-serve, crypto and Web3 positioning, list targeting only) and Stars (only your own channel or bot). Overview, 13 Nov 2026: https://tgads.net/hub/which-cabinet (C).
- Direct Gram cabinet (ads.telegram.org, 14 Nov 2026): Gram/TON only, "Anyone can post ads", minimum CPM 0.1 TON, no budget minimum stated; delivery to users in Russia UNVERIFIED.
- eLama: EUR 250 minimum, or EUR 0 start and pay for actual monthly spend; commission 20% standard, 22% VAT on top. Worked example at the standard rate: EUR 366 minimum payment (elama link above). Update 14 Nov 2026: the promotion is still live, commission 10% on the first top-up and 15% after for launches before 30 Nov 2026 (one snippet says 31 Oct); reseller minimum EUR 250 per try (https://try.elama.ru/telegram_ads; a Nov 2025 article said EUR 500). Account within 24 h, creative review up to three working days (elama.ru, 8 Mar 2026). Whether the EUR 250 is before or after commission and VAT: not verified.
- Click.ru: first top-up from EUR 250 since 9 Feb 2026 per https://tgadsspy.com/blog/telegram-ads-eur-cabinet-guide-2026 (C), stated before commission and VAT (14 Nov 2026); an earlier review said EUR 3,000 (https://ppc.world/articles/kak-zapustit-reklamu-v-telegram-ads-bez-2-mln-evro-obzor-servisov/, Aug 2025 terms). Click.ru's own page was not opened: not verified.
- Magnetto and OneSpot (14 Nov 2026): minimums quoted as EUR 250, 500 and 1,500 by different sources; primary pages not read.
- MTS Marketolog PRO: EUR 250 via eLama or 50,000 RUB direct (https://elama.ru/blog/mts-marketolog-mts-marketolog-pro-ili-kabinet-telegram-ads-chto-vybrat-dlya-zapuska-reklamy/, Mar 2025); a Sept 2026 eLama table lists a MegaFon cabinet at EUR 100 (https://elama.ru/blog/skolko-stoit-reklama-v-telegram/). Magnit Ads: nothing found, not verified.
- Leakage: one Oct 2026 guide estimates about EUR 800 of a EUR 1,000 deposit reaches impressions after 10-30% commission, VAT and a 3% levy (https://www.carrotquest.io/blog/telegram-ads/, C). Plan on about 25% lost on every top-up.
- Can a private person register? eLama's Feb 2026 page mentions only "юрлиц и ИП" in the zero-budget offer and says nothing on individuals (https://elama.ru/blog/popolnyaem-balans-telegram-ads-instrukciya/). An Aug 2025 review says eLama takes "и физические, и юридические лица" and Click.ru takes self-employed too (ppc.world link above). Payment method and residency requirements: not verified. Ask reseller support first, before anything else.
- Update 14 Nov 2026: the EUR 0 start and postpay are stated for companies and ИП only. The only official mention of individuals is a 7 Nov 2025 eLama article ("российские юрлица, ИП и физические лица" paying "через российские банки") about new countries; residency is not discussed. UNVERIFIED for a private person. Click.ru, Magnetto, OneSpot: none confirms accepting a private payer; primary pages not read.
- Payment (14 Nov 2026): eLama's wallet page lists bank account, e-wallet or bank card without the card type; sellers of card services claim Telegram Ads refuses Russian cards (conflict, interested sources). Open.

Formats, targeting and rules
- Sponsored message: up to 160 characters and one button; image (JPEG/PNG up to 5 MB) and video (MP4, 3-60 s) through resellers; search ads promote only channels and bots (tgadsspy guide, updated 24 Sep 2026, C).
- Bot placement: ads inside bots, EUR cabinet since 2025 (https://blog.click.ru/market-news/v-telegram-ads-poyavilas-reklama-vnutri-chat-botov/). On 15 Sep 2026 a "Banner in Bot" format added interest and subscription targeting; text and logo only; host bots need at least 1,000 monthly users (https://kod.ru/telegram-ads-reklama-v-botah). Another guide says 1,000 unique users per day: sources conflict.
- Targeting (EUR cabinet): country (required), language, interests, device, subscribers of named channels, up to 100 named channels, 40+ topics, named bots, search queries, retargeting; audience size is not shown (carrotquest and tgadsspy). Targeting cannot be edited after creation and a submitted budget cannot be lowered (A: getting-started page).
- Links: Telegram's ad rules (https://ads.telegram.org/guidelines, checked 14 Nov 2026) and the getting-started page agree: text 160 characters, no line breaks, one link; the destination must be a Telegram bot or channel, not an external site; bot start parameters are allowed; the bot needs a profile image and complete texts and must answer commands. Telegram's statistics count bot starts after an ad view (A). This settles the old conflict: `creative-specs-telegram-ru.md` row 6 saying an external site is allowed is wrong and needs correcting.
- Moderation, https://ads.telegram.org/guidelines (A): no privacy-policy requirement in the ad rules (14 Nov 2026). 5.4 bans unsupported superlatives such as "highest incomes" and clickbait; 5.7 bans get-rich-quick offers; 4.2 requires a bot to respond to commands and benefit users; 4.3 bans bots that mainly redirect elsewhere and data-harvesting "call me back" destinations; 4.7 requires ad language to match the target channel and destination. Avoid "earn X" and income promises.
- In practice (one agency, Sep 2026): `/start` must reply instantly; add command menu, About, Description and avatar; avoid a phone request in the first message (https://aksanov.digital/blog/telegram-ads/prodvigaem-bot, C). A practitioner in a recruitment niche says their ads "passed moderation with difficulty" (https://www.sostav.ru/blogs/281648/66059, Aug 2025, B/C).

Prices
- Floor: Telegram cut the minimum CPM for channel, bot and search ads in Russia from EUR 1 to EUR 0.15 on 27 Aug 2026 (https://ppc.world/news/telegram-ads-snizil-minimalnyy-cpm-v-sem-raz/); EUR 0.70 for topic, user, language or geo targeting; images add 50-80%, video 70-100% (carrotquest). An eLama table of 1 Sep 2026 still lists EUR 0.60 and 0.75: treat it as stale, unconfirmed. Another source (14 Nov 2026 research) says the floor was raised to EUR 0.75 the next day: conflict, current floor not verified.
- Actual average CPM about EUR 0.97-0.98 in Q2-Aug 2026 (Magnetto via carrotquest; SA Media via tgads.net). The floor is the auction minimum, not the price paid.
- Cost per bot start: no official figure; all values self-reported:
  - Vacancy niche, lead = message to the bot, Aug 2025: search ads EUR 0.06-0.30, channels about EUR 1.06, bot placement EUR 0.80-1.50, user targeting EUR 2+; only 7-10% of leads qualified (Sostav 66059, B/C). It is one agency-adjacent post and the EUR 0.15 floor is new.
  - Job-search interest, Oct 2023-Jan 2024, 177,736 RUB spent: bot 80.77 RUB per activation, zero applications from 37 activations; a channel was 85.5 RUB per subscriber (https://elama.ru/blog/podpischiki-po-855-rub-dlya-oflayn-biznesa-keys-reklamy-kanala-v-telegram-ads/, C, old).
  - Trading-education bot: 2,259 starts at EUR 0.30-0.46 each (agency, undated, https://ads-telegram.pro/case_reklama_tgads_prodvigenie_bota, C).
  - Two shop-builder bots in a 2025 Habr piece: EUR 4.32 and EUR 13.53 per start (https://habr.com/ru/articles/1087158/, C). Education bot about 190 RUB per start, 10% bought (aksanov link, C).
  - Agency case on a EUR 1,000 test: 169 RUB per bot subscription (vc.ru, 22 Apr 2026, secondary, C).
  - Spread EUR 0.06 to EUR 13.5; the cheap end is search ads in one narrow niche.
- Realistic test: EUR 250 gets an account; a meaningful test is EUR 300-500 over 3-5 targeting and creative combinations (adsgram guide; tgadsspy suggests EUR 800-1,000). Effort 3-4 days plus moderation.

Stars cabinet
- Channel and bot owners can pay for ads with Stars held on their own balance "at a special rate with a 30% discount"; start from Balance/Monetization, "Buy Ads" (https://core.telegram.org/api/stars, A). A 2025 write-up: only the entity that funded the cabinet can be advertised, 1,000 Stars minimum top-up, 50 Stars minimum per 1,000 impressions, text only, you pick channels or bots, earned Stars wait 21 days (https://teletype.in/@up_dohod/starsadd, B, Apr 2025). 1 Star = USD 0.02 ad credit versus about USD 0.013 withdrawn (tgadsspy Stars guide, C).
- A bot that sells for Stars needs a balance before it can advertise itself. How to put Stars on a bot's balance without sales: not verified. Wait until the bot has earned Stars (21-day hold). Targeting is lists of channels and bots, not interests.
- Labelling note (platform requirement): one Habr author argues the Stars cabinet without an intermediary gives no contract and no legal way to get ad identifiers for Russian-aimed ads (https://habr.com/en/posts/950846, Sep 2025, one person's opinion). Poor fit for Russian-aimed ads on that reading. Whether the Stars ad credit buys Telegram Ads placements is unconfirmed, see `metrics-telegram-bot.md`.

### 3. Paid posts in channels (посевы)

Exchanges and pricing
- Telega.in: escrow, funds reserved at order creation and passed on after publication is confirmed (https://elama.ru/blog/kak-zapustit-reklamu-vtelegram-cherez-elama-ibirzhu-telega-in-podrobnaya-instrukciya/, Nov 2025). Commission "около 15%" on top-up (https://elama.ru/blog/5-birzh-reklamy-v-telegram-kanalah-plyusy-minusy-komissii-i-poleznye-fishki/, 1 Oct 2026); "около 12,5%" or "до 30%" in a June 2026 piece that also claims a 50,000 RUB minimum eLama's pages do not state (https://www.sostav.ru/blogs/291402/91837, a vendor advertorial for a competitor). Treat commission as 12.5-15% and the minimum as unclear. The site is behind a captcha: not verified. Whether a private person can pay: not verified; eLama resells access (postpay offer, chiefly for businesses).
- Pomogach.io: claims no platform commission, 1,000 RUB minimum, free marking, 3,000+ channels (same Sostav piece, C, self-promotional).
- Epicstars: pro access 4,999 RUB a month, manager service from 200,000 RUB. TeleTarget: no advertiser fee, prepay before approval (eLama, 1 Oct 2026).
- Price per post: 5-15k subscribers 1,500-8,000 RUB; 50-100k 15,000-50,000 RUB (https://www.sostav.ru/blogs/290239/90524, 11 Jun 2026); niche regional channels 250-1,000 RUB, test budget 10,000-50,000 RUB; Q4 prices up 20-40%; median 2,326 RUB per 1,000 views in a Pomogach study of 3,144 channels (https://dtf.ru/howto/5129740-kak-kupit-reklamu-v-telegram-kanalah, vendor-adjacent, C).
- Cost per subscriber 40-800 RUB by niche per an expert survey (https://ppc.world/articles/skolko-stoit-podpischik-v-telegram-obzor-50-tematik/, 12 Feb 2026). By topic, "career" in Telegram Ads is EUR 3.06 and IT EUR 2.31 per subscriber from Magnetto, as quoted there.
- One bot case: an HR company's salary-check bot, four channels, 850 bot starts and 600 channel subscribers at 109 RUB each, Aug 2025, budget "125 000" with no currency (https://workspace.ru/cases/bot-zp-chek-kotoryy-privel-podpischikov-po-220-v-telegram-kanal-hr-kompanii/, C). Budget divided by starts is about 147 per start: my arithmetic, assuming RUB.
- Realistic test: 10,000-25,000 RUB for 3-5 small channels (5-15k subscribers, ER above 2%, clean TGStat view graphs), one start payload each, buy 1/24 posts; judge by activation, not starts. Effort about 1 day setup plus about 1 hour per channel vetting. Check first that your payment method works and who does the labelling.

Vetting channels
- Tools: TGStat has a free tier but its pricing page returned 403: paid details not verified. Telemetr has a trial; a paid plan from 2,750 RUB a month was seen in a snippet of https://telemetr.me/profile/balance (D). The free bot @labelup_bot gives about five checks a day per one Habr author (https://habr.com/en/articles/952132, Sep 2025, B).
- Markers: view graph where reach jumps hours after posting; subscriber spikes without mentions or ad placements; ER above about 50% or below 2%; first-24h views under about 20% of subscribers (habr link; https://ppc.world/articles/kak-proverit-telegram-kanal-prezhde-chem-kupit-v-nem-reklamu-4-markera-nakrutki-instrumenty-chtoby-ih-zametit/, 2023). Thresholds differ by source, none is authoritative. The same Habr author claims 80% of channels are inflated; unsourced.
- Cheap CPC from a dirty channel is worthless: one marketer got 82 RUB per click and 6 purchases (habr link).

Direct purchase from an admin
- Prepay with no guarantor is the main risk: an admin can vanish after payment, and labelling then falls on the advertiser (DTF link). Direct is 5-15% cheaper than an exchange but costs 15-30 minutes of negotiation per channel; fine for 3-5 channels a month (Sostav 11 Jun 2026). Safer: Suggested Posts, or paying half after the post is live. Check the channel in TGStat first and ask for a screenshot of the admin's own analytics for past posts (my suggestion, not a sourced practice).

Suggested Posts
- Since 1 July 2025 anyone can DM a channel with the suggest-post icon and offer Stars or TON; the owner approves, edits or declines; if the post is deleted before the minimum age Telegram refunds the advertiser (https://core.telegram.org/api/suggested-posts and https://telegram.org/blog/checklists-suggested-posts, A). Price bounds and Telegram's cut are config values not read: not verified. Works only for channels with the feature on. Whether a card can buy Stars in the advertiser's country: not verified. Test: two small channels, price negotiated in DM.

### 4. Other in-Telegram routes

- Ads in other bots: the Telega.in catalogue lists price per 1,000 users 12-41,958 RUB, CPM model 200-800 RUB per 1,000 impressions, mass mailing 1,500-30,000+ RUB, as of late Aug 2026 (https://elama.ru/blog/skolko-stoit-reklama-v-telegram/, C). It shows bot rating, active users, base check date and reviews (https://elama.ru/blog/obzor-interfeysa-birzhi-telegram-kanalov-telega-in/, Nov 2025). Host bots need at least 1,000 active users (https://telega.io/blog/monetizing-a-telegram-bot-how-to-add-your-bot-to-the-telega-io-catalog-and-start-earning, the international sibling). Test 4,000-5,000 RUB per category with two bots whose users match your audience; weakest quality evidence, so run it after a channel test shows what a good start looks like.
- Chat-bot ad networks: a practitioner who says he spent over a million rubles recommends Barzha for small budgets, 4,000-5,000 RUB per category to see who arrives, optimisation worthwhile only above 50,000 RUB a month, switch off bots with over 40% unsubscribes, avoid "earn-by-watching" and adult bots, and warns that "4 RUB per subscriber" buys junk (https://habr.com/ru/articles/1002554 and https://vc.ru/id3469287/2752046-reklama-v-chat-botakh-telegram, B, his own channel promoted). SubGram sells channel subscribers only. Neither buys bot starts directly.
- Mini-app networks: an Adsgram test of USD 10 gave 168 clicks, CPC USD 0.06, 77 installs, zero revenue (https://www.printmoneylab.com/2026/04/mini-app-builder-episode-4-honest-numbers.html, Apr 2026, B). The first campaign was rejected until the target language was set to English only. Cheap installs, no payers: poor fit.

## B. Outside Telegram

### 5. Yandex Direct

- Minimum money: "Минимальный размер платежа — 300 руб. без учета НДС"; USD and EUR 15 each (https://yandex.ru/support/direct/ru/payments/faq, official). The 1000 RUB page cited in `traffic-sources.md` is superseded for this question.
- Individuals: an invoice can be issued to a физическое лицо; accounting documents are not mailed automatically (same page). Self-employed (самозанятый) status was not mentioned: not verified.
- Non-resident: "Принадлежность к нерезидентству определяется страной, которая была выбрана при регистрации аккаунта в Директе" (same page). Non-residents prove it with a passport copy, residence permit or tax certificate; the check takes "от трех дней"; then electronic payments credit in 15 minutes to an hour, bank transfers from other countries up to ten days. Which cards a non-resident account accepts is not stated: ask support before topping up.
- Direct bot link: no official page found that allows or forbids a `t.me/<bot>` destination (checked https://yandex.com/support/direct/ru/troubleshooting/moderation and https://yandex.com/support/direct/ru/moderation/ad-rules.md; the latter says only that for an ad leading to a messenger you fill in the organisation name and description in the messenger). Not verified.
  - The official wizard "Подписчики в телеграм-канал" (channels, not bots) sends the click to an auto-built promo page and tracks joins with an invite link and the service bot `yandex_advert_bot`; the channel must be public (https://yandex.ru/support/direct/ru/campaign-master/telegram, official).
  - A 2023 ppc.world review: direct-to-channel ads work but cannot be optimised on joins, so use "Максимум кликов"; a page with a Metrika counter allows goals and pay-per-conversion; "подключить счетчик Метрики можно только на сайт" (https://ppc.world/articles/kak-reklamirovat-telegram-kanal-cherez-yandeks-direkt-obzor-vseh-vozmozhnostey/amp/, vendor, 2023-08-16).
  - "Ads without a site" in Мастер кампаний builds a landing page but is "available only to clients in Russia" (https://yandex.ru/support/direct/ru/campaign-master/without-site, official). A non-resident account may not get it: not verified.
- Landing-page rules: reachable, contact and legal data, matches the ad, no popups (https://blog.click.ru/moderaciya-obyavlenij-v-yandeks-direkte-i-google-ads/, 2024-03-16, and the Direct FAQ; vendor plus official). If the page cannot be checked the ad is rejected.
- Tracking a bot: UTM is ignored by Telegram; only `https://t.me/Bot?start=<tag>` reaches the bot as `/start <tag>` (https://graspil.com/post/en_utm_for_telegram_bot, snippet only; https://vc.ru/marketing/2125310-utm-treking-dlya-telegram-botov-analitika, 2025-07-30, vendor). A Metrika goal on the button click is what Direct can optimise; a real "bot started" event needs an offline-conversion upload from the bot to Metrika: no step-by-step source found, not verified.
- Special categories: the special-categories page lists restricted topics, for example "Заработок" under financial services (https://yandex.com/support/direct/ru/moderation/special-categories.md, official). Check the product's topic there; for a borderline topic plan on a rejection and an appeal; avoid guarantee or income claims.
- Reported costs: one bot case, Sostav 2026-06-05, agency anecdote (https://www.sostav.ru/blogs/281648/89658): a neuro-photo bot, 300,000 RUB planned for a month, 548 sales at 216 RUB, 8,440 subscribers; best set-ups 170-250 RUB per sale, Мастер кампаний on conversions 170-190 RUB. The article does not say how the bot was linked, how conversions were tracked, or the CPC or cost per start. 548 x 216 RUB is about 118,000 RUB, so the figures do not add up: a pointer, not a benchmark. No 2026 source gave a cost per bot start.
- Realistic test: about 10-20k RUB, search on intent queries with РСЯ off at first; effort 4-5 days; needs a landing page; the usual obstacles are non-resident documents (if they apply) and topic moderation. If those resolve, search is the better paid test than VK because it shows intent.

### 6. VK Ads

- Minimum: "Минимальная сумма для пополнения баланса VK Рекламы — 2440 руб с НДС"; 2,000 RUB reaches the balance because VAT is 22% (https://elama.ru/blog/oplata-reklamy-vkontakte-dlya-fizlic-ikompaniy-poshagovaya-instrukciya/, vendor, 2026-02-15). The official ads.vk.com/help was not reachable: not verified at source.
- Individuals can top up by card tied to VK ID, SBP, VK Pay, SberPay, T-Pay, Gazprom Pay, mobile payment or YooMoney (same page, vendor). Sole traders and companies pay from a Russian resident account. Foreign cards and non-resident individuals: "check with support", not verified.
- Direct bot link: not verified. The only item found says Telegram channels and invite links pass moderation in the new cabinet, quoting agency managers (https://vc.ru/marketing/705101-v-novom-kabinete-vk-reklama-poyavilas-vozmozhnost-reklamirovat-telegram-kanaly, about 2022-23, snippet only, stale). Treat a direct `t.me` destination as "try one ad and see".
- Formats for a bot: the one VK-to-bot case found used a VK chat-bot via community messages, not Telegram (https://m.vk.ru/@mrelnikova_target-keis-target-vk-reklama-21-zayavka-po-345-dlya-turagentstva, anecdote, 2026-03-12 to 03-25): 21 requests, 14,515 RUB spent of which VK bonuses covered half, 691 RUB per request on total spend (about 346 RUB on own money). Other formats for a site or Telegram destination: not verified.
- Moderation: the creative must match the linked page, sites must work without errors, "гарантированный результат, быстрый заработок" is banned (https://blog.click.ru/target/pravila-reklamy-v-vkontakte-kak-projti-moderaciyu/, vendor, 6 Feb 2026). VK pixel specifics: not verified.
- Prices (vendor guidance, not bot-specific; https://workspace.ru/blog/skolko-stoit-reklama-v-vk-ads-v-2026-godu-byudzhet-na-test-zayavki-markirovku-i-dokumenty/, 2026, undated): CPC 10-40 RUB in simple niches, 50-150 RUB or more in competitive ones; a test "от 10-20 тысяч рублей", "иногда хватит 10-15 тысяч". Illustration, assumptions mine: at 30 RUB per click, 10,000 RUB buys about 330 clicks; if a third start the bot, about 110 starts, before any trial-to-paid loss.
- Same audience as Yandex search? Broad interest targeting is plausible in VK, but whether it matches people actively searching is not verified. Effort about 3 days (cabinet, creatives, moderation); cheaper to start than Direct, weaker intent.

### 7. Other paid

Almost nothing usable was found; nothing here is a recommendation.
- Bloggers and native placements: a non-Telegram marketplace for niche bloggers: not found. Habr, vc.ru, Dzen and Avito advertising terms: not verified.
- CPA networks: a search for networks paying per bot start returned nothing usable. Admitad, Leadgid, Click.ru: not verified. Click.ru resells ad cabinets; whether it accepts a non-resident payer: not verified.
- Dzen: posts allow clickable links (https://postium.ru/posty-v-yandeks-dzen/, snippet only). Rules on links to bots and the paid-promotion minimum: not verified (dzen.ru/help returned 404).

### 8. Unpaid, Russian-language

All results are founders' accounts; none is an audited benchmark. Several official pages (ads.vk.com, Pikabu, Dzen, TenChat rules) returned 404 or were blocked.

| Platform | What works | What gets removed | Source and quality |
|---|---|---|---|
| Habr | Technical write-up by the author. One 2025 post: 42 users from Habr and 1 from vc.ru for the same text, cost 0 | Promotion outside company blogs; AI text (`organic-distribution.md`) | https://habr.com/ru/articles/1001224 (403 to me; figures from a search summary, snippet only) |
| Habr (2) | Library/tech post 6k views; bot-introduction post about 250 registered; off-topic post no interest | Not stated | https://habr.com/ru/articles/934016 (read; 2025-08-04, final tally 300 users, mostly one friend's group) |
| Pikabu | Same author: "лучше, чем на ДТФ, но далеко до хабра"; life-story tone adapted to the audience | Not verified; rules page 404 | Same article |
| DTF | Gaming audience "didn't convert"; reposted non-technical text did worse | Not verified | Same article |
| vc.ru | Business and digital cases with real obstacles; one source says it suits B2B bots | Posts promoting commercial services; aggressive links; ad-only blogs can be restricted until a Pro subscription | https://vc.ru/rules (official); Habr 951194 (2025-09-27, vendor) |
| Dzen | Everyday topics; politics and "hyped" headlines risk bans | Claim that Dzen "банит за любой проступок"; no example | https://habr.com/ru/post/951194 (read, anecdote) |
| TenChat | Personal experience and networking, not lead-gen; one company raised average reach 73-fold after changing from cross-posted text | Not found | https://ppc.world/articles/kak-my-izmenili-smm-strategiyu-i-uvelichili-sredniy-ohvat-v-tenchat-v-73-raza-keys-roistat/ (snippet only) |
| Setka | hh.ru's network for tech, digital and creative people; relaunch March 2026 (https://www.sostav.ru/blogs/249788/81499, snippet only) | Not found | Fit good on paper; link and self-promo rules not verified |
| StopGame (contrast) | n/a | A post about the bot was removed as advertising, repeat means permanent ban | Same Habr 934016 article |

- vc.ru: rules do not set a launch-post category or AI-text ban; a link to your own project is tolerated "пока служат сообществу" and not for commercial use (https://vc.ru/rules, official). A paid subscription is commercial, so a post framed as an ad is the risky reading.
- Habr: the rules page (https://habr.com/ru/docs/help/rules/) says app developers may link a store page; a bot is not a store page. The "Я пиарюсь" hub and the company-blog requirement: not verified (hub page 404). Whether a post about a bot with a paid tier is accepted outside a company blog: ask. Cost 0 but about 2-3 days of writing per post, each with its own `?start=` tag; the audience leans to developers.
- Topic communities on VK and Pikabu, Habr Q&A, Yandex Кью: rules and tolerance for a bot link not verified. A post that answers a question and mentions the bot once is the usual safe form and the least evidenced. Setka, TenChat, VK communities: about 1 day each, evidence none.
- Video: YouTube is slowed in Russia; surveys conflict (usage 72% to 42% in a TelecomDaily survey, versus an audience of 22.4 million per another source), https://www.mentoday.ru/entertainment/news/08-07-2026/uskorilsya-vopreki-zamedleniyu-za-polgoda-auditoriya-youtube-v-rossii-vyrosla-do-22-4-mln-chelovek/ (snippet only). RuTube and VK Видео/Клипы accept short vertical video up to 60 seconds; link rules in descriptions not verified; no short-video anecdote with numbers for bots found. Effort 1-2 days per clip.
- AI-written text: Habr bans it. vc.ru has no rule on the page read. Others: not verified. Write launch posts by hand.

## Attribution, landing page, mistakes

### Attribution

- One payload per placement, everywhere. Telegram documents `https://t.me/<bot>?start=<payload>`, characters A-Z a-z 0-9 _ - only, up to 64 characters, delivered as `/start <payload>` (https://core.telegram.org/bots/features#deep-linking, A). UTM on a bot link is ignored; encode source and creative in the payload. Channel invite links count only channel joins, not bot starts. Telegram Ads reports bot starts per ad itself, but a per-creative breakdown needs the payload (vendor wikis, C). A user who drops after `/start` shows in your logs, not in Telegram's.
- The repo's label format is `src_<label>` (`metrics-telegram-bot.md`, Attribution); examples from the research, before that convention: `tgads_srch_kw1_v1` (search ad, keyword 1, creative 1), `tgads_bot_v1` (bot placement), `ch_<tgstat-slug>_2611` (channel post, month and year), `tg_mail_<botslug>` (mailing), `sp_<channel>` (Suggested Post), `cat_<name>` (catalogue). Log the payload with the first message and again at trial start and at payment, so each route is judged on trial-to-paid, not on starts.

### Is a landing page needed?

- Paid Yandex Direct: yes in practice. A Metrika counter exists only on a web page, Telegram strips UTM, Direct optimises only on goals Metrika sees, and direct-to-bot is not confirmed as accepted. The auto-built landing is limited to clients in Russia, so a non-resident account should plan its own page.
- VK Ads: probably, to count anything. A direct `t.me` destination may pass, but without a page there is no pixel and no breakdown beyond `?start=`.
- Unpaid posts: no. Readers click a link in the article; give each article its own `?start=habr`, `?start=vcru`. Effort for a one-page landing with Metrika: a day or two plus a few euros of hosting.
- Minimum page content: what the product does in one sentence and for whom; one screenshot or short demo; the trial and price without any promise of an outcome; the operator's contact and legal data; one button to `https://t.me/<bot>?start=<source>`; the Metrika counter with a goal on that button; a short cookie and privacy notice; opens in all browsers without popups. Whether Metrika needs a consent banner for Russian visitors, and what applies in the operator's country, were not researched.

### Bot versus website

- Destination: Telegram Ads accepts only Telegram destinations (settled 14 Nov 2026, section 2 Links); Direct and VK take a site, and a `t.me` destination is unconfirmed. A website takes UTM; a bot takes one `?start=` parameter and must log it itself.
- Counting: Metrika and pixels see the page, never the bot's first message. The start, trial and payment events live in the bot's database, so tracking is built in the bot before spend (`telegram-bot-launch-checklist.md`).
- Reach: a bot depends on the audience reaching Telegram (risk section); a website does not.
- Moderation: Telegram Ads tests the bot itself (instant `/start`, command menu, About, Description, avatar); Direct and VK test the landing page.
- Cost per start is cheap and misleading: starts can be bought for 24 RUB per 100 (https://vc.ru/smm-promotion/1215512-nakrutka-start-bota-telegram-za-5-minut-na-20-servisah-s-obnovleniyami-ot-2025-g, D). Count activation. For a website, count the first value event the same way.

### What a small advertiser gets wrong

1. Judging by cost per start: 37 starts at 80 RUB gave zero applications; the fix was a channel plus bot and a next step inside the bot (eLama case, aksanov).
2. One link for every placement, so nothing is attributable.
3. Choosing channels by subscriber count and price per post instead of ER and CPM.
4. Prepaying admins; ignoring Q4 price rises of 20-40%.
5. Buying pay-per-subscriber or "накрутка" starts.
6. A bot that does not answer `/start` immediately: moderators test it and reject silent bots.
7. Asking for a phone number in the first message; one agency also reports that a plain start link triggers an extra "allow messages" prompt on Android and loses people (single source, C).
8. Copying creatives from other ad systems; Telegram wants its own.

## Economics check and a cheap test

- Break-even cost per start = revenue per payer x share of starts that pay. Worked case from the research: one 30-day payer at an example price of 300 Stars, about USD 3.9 at the withdrawal value of USD 0.013 per Star (arithmetic from the tgadsspy figure; Telegram's fee on bot payments not verified); if 3% of starts pay (assumption, no data) and one month is all you keep, break-even is about USD 0.12 per start. Only the cheapest search-ad figures (EUR 0.06-0.30) and free routes come near that; everything else needs retention beyond month one. Measure trial-to-paid and month-2 retention before scaling spend (`metrics-telegram-bot.md` for the definitions).
- Test sketch (reuses `traffic-sources.md` section 6 stop rule): one channel at a time; fix the spend cap and the question before the first top-up (for example one top-up of about 10,000 RUB and "how many starts and how many paid trials"); count three things only: button clicks (Metrika), starts with the source tag (the bot's own log), paid subscriptions; judge on the cap, not on days; do not tune on one bad day. Each top-up, campaign launch and post is an outward-facing action and needs the owner's OK.
- Questions to put to platforms before paying (read-only): Yandex Direct support (via the bot or chat listed on https://yandex.ru/support/direct/ru/campaign-master/without-site): may an ad lead to `t.me/<bot>`, which category applies to the bot, what is needed from a non-resident individual, if that applies. VK Ads (use the cabinet help): the same plus documents for a private person. eLama: whether a private person can open Telegram Ads; whether the EUR 250 minimum is before or after commission and VAT; the current CPM floor; whether the direct Gram cabinet serves Russia (14 Nov 2026).

## Labelling (маркировка): who does it, one line per platform

Researched only as far as "who does it"; the law itself was deliberately not researched. Do not add detail until a project decides to handle it.
- Telegram Ads via eLama or MTS Marketolog PRO: marked automatically (eLama, Mar 2025), but the advertiser's legal name and INN are entered into the ad; no skip option documented (14 Nov 2026). Click.ru advertises marking tools. tgadsspy says ads for Russian users must carry an erid in text or URL (C).
- Stars/TON cabinets without an intermediary: no route, per the one opinion above.
- Telega.in: posts using its automatic marking go through ORD registration before launch; who is responsible when you choose not to use it is not stated (eLama, Nov 2025). Pomogach.io: free marking claimed. Telegrator: left to the advertiser. Direct admin deals: the advertiser (DTF).
- Yandex Direct and VK Ads: one research file says who files for a private person is not verified; `creative-specs-telegram-ru.md` Part A says both mark automatically (Yandex page). A 2026 VK vendor article lists labelling as a cost item without saying who files.
- Unpaid author posts (Habr, vc.ru, Pikabu): not applicable to an ordinary post; a post that is itself an advertisement is a different case, not researched.

## Where sources disagree (check before spending)

- Telegram Ads minimum CPM, Russia: EUR 0.15 (ppc.world, 27 Aug 2026; carrotquest, Oct 2026) against EUR 0.60/0.75 (eLama table, 1 Sep 2026); another source says raised to EUR 0.75 on 28 Aug 2026. The dated news item was weighted; unresolved.
- Reseller entry: EUR 250 (eLama, Click.ru per tgadsspy) against EUR 500 (most resellers) against EUR 1,500-3,000 (older reviews). EUR 250 is what eLama states itself; Magnetto and OneSpot quote 250, 500 and 1,500 (14 Nov 2026).
- Bot-placement eligibility: 1,000 monthly users (kod.ru, 15 Sep 2026) against 1,000 unique users per day (carrotquest, Oct 2026).
- Telega.in: commission 12.5%, about 15% or up to 30%; minimum none or 50,000 RUB; catalogue 16,000, 24,500 or 37,000 channels.
- Whether eLama takes private persons: yes (ppc.world, Aug 2025) against only legal entities and sole proprietors mentioned (eLama, Feb 2026); a 7 Nov 2025 eLama article names individuals paying through Russian banks. Unverified for non-residents.
- Russian cards on Telegram Ads: eLama wallet page lists a bank card without type against card-service sellers saying they are refused (interested sources). Unresolved.
- Telegram Ads minimum in Stars: 50 Stars per 1,000 impressions (carrotquest, teletype), possibly one shared origin.
- Link targets in Telegram Ads: external sites not allowed (ads.telegram.org/guidelines and getting-started page, A) against allowed (`creative-specs-telegram-ru.md` row 6). Resolved 14 Nov 2026 for "not allowed"; that row needs correcting.
- Marking for Yandex and VK: see the labelling section. Unresolved.
- TGStat bot catalogue: listed among six free bot catalogues (eLama, Mar 2026) against "a separate bot section and free listing: not found" (tgstat.ru, snippet). Unresolved.

## First-hand material and how far to trust it

- Practitioners (B): the Habr channel-vetting guide (Sep 2025; 82 RUB per click, 6 purchases); the mini-app builder's Adsgram test (Apr 2026); the chat-bot ad buyer on Habr and vc.ru (year not shown; promotes his own channel and a vendor); the Habr game-bot launch post (2025-08-04).
- Agency or vendor cases (C), all self-published to sell services: ads-telegram.pro trading bot, aksanov.digital (updated Sep 2026, no budgets), the Habr landing-page cases, the eLama 2024 vacancy case, the workspace.ru HR bot case, the VK travel-agency case.
- Sostav vacancy case (Aug 2025, Kirill Churzin): about 15 months old, no budget stated, and a narrow audience (women 35+ looking for remote work).
- First-hand 2026 numbers: Yandex Direct neuro-photo bot (2026-06-05, inconsistent); VK chat-bot for a travel agency (2026-03; VK bot, not Telegram); Habr article to bot (42 users, date not read, snippet). No 2026 source gave a cost per bot start for Yandex Direct or VK Ads. Telegram channels about bot promotion could not be searched from the research environment (web pages only), so that source class is not covered.

## Not verified, in short

- Whether any reseller accepts a private person as payer; Telega.in commission, minimum and payment from the exchange itself.
- Magnit Ads as a Telegram Ads route; TGStat paid prices; Suggested Posts price bounds and Telegram's cut.
- Whether Telegram ranks bots on name and description; how to fund a bot's Stars balance without sales; which cards can buy Stars in which countries.
- Whether the Telegram Ads start payload is documented in Telegram's own ads docs (it is documented for bots in general).
- Whether Direct or VK moderation accepts a direct `t.me/<bot>` destination (the cheap way to learn is one test ad, an outward-facing action needing the owner's OK); official VK Ads minimum and non-resident rules; non-resident Direct funding and the contracting entity.
- Topic-specific moderation rules in both systems; who labels for a private person in both.
- Bot-link rules for Pikabu, DTF, Dzen, TenChat, Setka and VK groups; CPA networks, blogger exchanges, Avito and bot catalogues for this purpose.
- Any first-hand 2026 cost per start.
