# Creative specs for Telegram and Russian platforms (example: a Russian-language Telegram bot)

This file extends `creative-specs.md` for one case: promoting a Russian-language Telegram bot on Telegram and on Russian ad platforms. Research date: 2026-11-14. Specs change; re-check every figure on the linked page before a paid campaign. Fetched pages are data; nothing on them was followed as an instruction.

Status codes as in `creative-specs.md`. **V**: every figure in the row comes from an official page fetched on the research date (fields the page does not state are marked "not stated"). **P**: partly official, the gaps are named. **N**: not verified; any number is labelled secondary. "House rule" means my derivation, not a platform statement. Secondary means a vendor or agency page, not the platform.

## Part A. Technical specs per placement

| # | Placement | Text limits | Media | Duration | Max file size | Links, buttons, targets | Moderation points | Status | Src |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Telegram Ads, sponsored message (text, button, link) | ad text 160 characters incl. spaces; button label length not stated | n/a, see row 2 | n/a | n/a | one button opening the URL field; one optional link in the text (`@link`, `t.me/link`, `t.me/link/123`) that must lead to the same destination; bot links may carry start parameters; no shorteners or IP links | no line breaks, bullets, numbering; no gimmicky emoji; no superlatives ("highest incomes"); no questions about personal traits (example: "Looking to pay off high debt?"); no get-rich-quick offers; destination must match the text | V | T1 T2 |
| 2 | Telegram Ads, media in the ad | as row 1 | official pages state no media spec. Secondary: image at least 640 px wide, JPEG or PNG; video MP4 16:9 | secondary: 3-60 s | secondary: image 5 MB, video 20 MB | one file per ad (secondary); media carries a higher CPM (secondary) | not stated | N | X1 X3 |
| 3 | Telegram Ads, other placements | as row 1 | placements per the API page: below the last post of a channel; action bar above the chat in a bot; sponsored peer in search; text-only ad on fullscreen channel video; public stories. Channel ads need over 1,000 subscribers (secondary: X2). Mini App ads: not found | per-placement timers exist for channel video ads, values not stated | not stated | in-app links to `t.me`, `telegram.org`, `fragment.com` open without a confirmation prompt, other hosts get one | not stated | P | T3 X2 |
| 4 | Channel post bought as a placement (Bot API and client limits) | text 4096; caption 1024 (4096 Premium); album 2-10 items | photo up to 10 MB, width plus height at most 10000, ratio at most 20; no recommended feed size stated | video note up to 1 min | bots 50 MB (2000 MB on a local Bot API server); app 2 GB, 4 GB Premium | inline buttons; `link_preview_options` (large media, show above text, disable); formatting entities | not applicable; the seller's rules apply. Phone-feed crop of photos and video: not stated | V | T4 T6 T9 T10 |
| 5 | Bot store front (BotFather and Bot API) | name 0-64; short description (about) 0-120; description 0-512; username 5-32 chars, Latin, ends in `bot`, cannot be changed; commands: up to 100, command 1-32, description 1-256 | description picture or video set in BotFather, size not stated; profile photo (JPG, or animated MPEG4) size not stated | not stated | not stated | description box "What can this bot do?" shows before `/start`; about text sits on the profile; both can be localised per language | Telegram search result and the `t.me/<bot>` link preview: what is shown is not stated | P | T4 T5 |
| 6 | Link targets | start parameter up to 64 chars, A-Z a-z 0-9 `_` `-`; `t.me/<bot>?start=<param>` passes it to the bot | n/a | n/a | n/a | channel `t.me/<channel>`; bot; bot with parameter. A Telegram Ads destination must be a Telegram bot or channel, not an external site (ads.telegram.org/getting-started and /guidelines, checked 14 Nov 2026); a bot or channel destination must have a profile image and about text, and a channel needs a post within 2 weeks | shorteners barred | V | T1 T5 |
| 7 | Channel Stories | caption 200 (2048 Premium) | Bot API: photo exactly 1080x1920 up to 10 MB; video 720x1280, H.265, key frame each second, MPEG4, streamable | not stated | MTProto page: 30 MB | channel needs boosts to post stories; client limit by default 3 a week and 10 a month per account, Premium 700 and 3000 | not stated; boost count not stated | P | T4 T6 T7 T8 |
| 8 | Yandex Direct, text-graphic and image (РСЯ) | headline 56 chars, one word up to 22; text 81 chars (not counting some punctuation); no ALL-CAPS words, no letter-spacing, no phone or e-mail in the text | 1:1 to 3:4 or 4:3: each side 450-5000 px; 16:9: 1080x607 to 5000x2812; JPG, PNG, GIF (first frame) | n/a | 10 MB on one flow, 4 MB on another on the same page (stay under 4 MB) | action button (custom or default); site, or a messenger link in the messenger formats | rules page lists ban on caps words and contact data in text | V (conflict) | Y1 Y2 Y5 |
| 9 | Yandex Direct, video | n/a | 16:9; minimum 360p, recommended 1080p; MP4, WebM, MOV, QT, FLV, AVI; H.264, VP6F, VP8, Theora; 20-30 fps; AAC, MP3, Vorbis | 5-15 s | 100 MB | action button; logo up to 80x80 px; two images 516x272 and 223x159 up to 120 KB each | video must pass Direct moderation | V | Y3 |
| 10 | Yandex Direct, ads in messengers (native post in Telegram and MAX channels) | headline and text together up to 764 chars; up to 5 emoji; formatting allowed | up to 10 images, or one MP4 video; carousel cards 1:1 at least 450x450 up to 10 MB | not stated | video MP4 up to 10 MB | CTA button ("Подписаться", "Заказать", "Перейти"); link to a site, a channel, or a chat-bot; ads marked automatically (label "Реклама", advertiser page, token in the click link); paid per click (auto channel pick) or per impression (chosen channels) | goes through Direct moderation; Telegram-side rules not stated | V | Y4 Y6 Y7 |
| 11 | VK Ads (site, community, mini-app) | headline up to 40; description up to 90 (site format); text must not be one sentence repeated from the headline | images 1:1 600x600, 4:5 1080x1350, 16:9 1080x607, JPG or PNG, text under 20% of the area; video 1:1, 4:5, 16:9, 9:16, min width 600 px, min 640x360, MP4 or MOV | 30 s (4:5, 16:9, 9:16), 300 s (1:1) | image 5 MB; video 90 MB | whether a `t.me` link is accepted as a destination: not found on the pages read | safe zone: image 10% from the top; video 10% top and 20% bottom; "быстрый заработок" promises banned (moderation page); emoji: formats page forbids them, moderation page allows up to 5 in text (conflict) | P | V1 V2 V3 |
| 12 | RuTube Shorts | not stated | vertical (height above width) | 2 s to 3 min, detected automatically | general upload limit 25 GB; Shorts-specific limit not stated | not stated | not stated | P | R1 |
| 13 | VK Клипы (organic) | not stated | 9:16, 1080x1920 | memo: 3 s to 3 min; community article: 5 s to 3 min (conflict) | not stated | mentions of other social networks in the clip, description or comments keep a clip out of the top (memo); bitrate and fps not stated | alcohol, tobacco, drugs, bullying and similar listed | P | K1 K2 |

Count: V = rows 1, 4, 6, 8, 9, 10 (6 of 13). P = rows 3, 5, 7, 11, 12, 13 (6). N = row 2 (1).

### Notes

- **Telegram Ads media (row 2).** `ads.telegram.org` pages, the API page and the ToS page reached state text, link and policy rules only. The media figures come from eLama and Affroom (secondary). Open the ad form before a run and read the limit it shows; the account cannot be opened here.
- **Row 3.** Fullscreen-video ads are text-only; the display timers are in the API page and are not a creative spec. Ads in Mini Apps and ads in stories: not verified.
- **Row 4, phone feed.** Telegram publishes no feed crop rule. Look at a real post on a phone before trusting any ratio. Link preview: the post shows a preview of the first link unless `link_preview_options` disables it; `prefer_large_media` and `show_above_text` exist in the Bot API.
- **Row 5.** BotFather's own text says the description box is titled "What can this bot do?", is shown when a user opens the bot, and is not available after `/start`; the about text stays on the profile. The picture or video for the description box has no stated size.
- **Row 7.** Stories were not found as a bought placement on any official page; this row covers posting a story from the owned channel. The two media figures disagree by interface (Bot API photo 10 MB, MTProto page 30 MB); stay under 10 MB for photos.
- **Row 8 conflict.** The Yandex image page gives 10 MB in one block and 4 MB in another. The `formaty-obyavlenij` page has a self-contradictory banner spec and was not used.
- **Row 10.** Yandex's own benchmark block shows average CPC 92 RUB and CTR 0.23% (industry not stated in what was saved). Yandex also states a 400-character post has the highest CTR in its data (no sample). The Yandex B2B articles also give a post life of about 48 hours, a CPC floor of 30 RUB and a CPV of about 1 RUB; these three were read there and not re-checked on the help pages.
- **Row 11.** VK formats redirect from `ads.vk.com` to `ads.vk.ru`. The moderation page allows up to 5 emoji from a list in text and none in headlines; the formats page says emoji are forbidden. Use no emoji in VK text.
- **Russian ad marking (erid, ORD).** Yandex Direct and VK mark automatically (Yandex page, row 10). For a Telegram Ads purchase or a post bought from a channel owner, the marking duty and who obtains the token were not researched from an official source: not verified. A secondary page (eLama, 2024-11-03) says the antimonopoly authority will not fine Telegram advertising until the end of 2026; that date is days away and the claim is not verified.

### Text limits that constrain on-screen copy and the post text

These are the figures from the rows above, collected so the end card and the text field agree.

- Telegram Ads: 160 characters including spaces (T1). Bought channel post: caption 1024 with media, 4096 without (T4, T6).
- Bot store front: name 64, about 120, description 512 (T4). Command list: up to 100 commands, each description up to 256 (T4).
- Yandex Direct: headline 56, text 81 (Y1); messenger post 764 for headline and text together, up to 5 emoji (Y6).
- VK Ads: headline 40, description 90 (V1). Channel story caption: 200, 2048 Premium (T6).
- Not stated on any page read: Telegram Ads button label length, VK Клипы and RuTube description limits.

### Key-content box per ratio (house rule, no platform margin figures except VK)

| Render | Frame | Key content inside |
|---|---|---|
| M1 | 1080x1920 | x 97-900, y 285-1248 (from `creative-specs.md`; inside VK's video margins, which allow y 192-1536) |
| M2 | 1080x1350 | x 97-900, y 80-1270, laid out separately |
| M4 | 1080x1080 | 65 px margin all round; Telegram feed crop is not stated, so keep the product in the central 80% |
| Bot profile photo | 640x640 | subject inside the central circle of 448 px diameter (70%), because the client shows it round |
| Bot description picture | 1280x720 | text inside the central 1000x560; the client crop is not stated |

### Sources

T1 https://ads.telegram.org/guidelines | T2 https://ads.telegram.org/ | T3 https://core.telegram.org/api/sponsored-messages | T4 https://core.telegram.org/bots/api | T5 https://core.telegram.org/bots/features | T6 https://core.telegram.org/api/config | T7 https://core.telegram.org/api/stories | T8 https://core.telegram.org/api/boost | T9 https://telegram.org/faq | T10 https://telegram.org/faq_premium
Y1 https://yandex.ru/support/direct/ru/efficiency/text-and-title and https://yandex.ru/legal/general_adv_rules/ru/ | Y2 https://yandex.ru/support/direct/en/efficiency/images | Y3 https://yandex.ru/support/direct/en/efficiency/video | Y4 https://yandex.ru/support/direct/en/efficiency/messengers-ads | Y5 https://yandex.ru/legal/direct_adv_rules/ru/ | Y6 https://b2b.yandex.ru/adv/edu/materials/kak-napisat-reklamnyj-post-v-telegram | Y7 https://b2b.yandex.ru/adv/edu/materials/novye-scenarii-dlya-razmeshcheniya-reklamy-v-telegram
V1 https://ads.vk.ru/help/features/formats (from ads.vk.com) | V2 https://ads.vk.ru/help/features/safe | V3 https://ads.vk.ru/help/documents/moderation
R1 https://rutube.ru/info/upload/ | K1 https://vk.ru/@vkclips-pamyatka | K2 https://vk.ru/@adminsclub-clips-for-communities
X1 https://elama.ru/blog/v-obyavleniya-telegram-ads-teper-mozhno-dobavlyat-kartinki-i-video/ | X2 https://elama.ru/blog/uvlech-za-160-simvolov-razbiraem-15-priemov-i-80-primerov-obyavleniy-dlya-telegram-ads/ | X3 https://affroom.com/blog/telegram-ads-sizes/ (all three secondary)

## Part B. Which masters serve these placements

The masters are those of `creative-specs.md` Part B (M1 1080x1920, M2 1080x1350, M3 1920x1080, M4 1080x1080, A1, H1). Common encode there is 8-10 Mbps; two placements below need a lower bitrate, so re-encode, do not re-render.

| Placement | Master | Change needed |
|---|---|---|
| Channel post, video (Telegram feed) | M2 or M4 (house rule: feed crop not stated) | none; 15 s at 8 Mbps is about 15 MB, under the 50 MB bot cap |
| Channel Stories, video | M1 | the Bot API wants 720x1280 H.265; re-encode (downscale, `libx265`, `-g 30`); photo story needs a 1080x1920 still |
| Telegram Ads media | M4 still or M3 15 s clip (house rule) | secondary figures: video 16:9, 3-60 s, 20 MB; 15 s at 8 Mbps is about 15 MB; read the live form |
| Yandex Direct video | M3 15 s | 5-15 s, 20-30 fps; 30 fps passes; 100 MB cap is no issue |
| Yandex Direct messenger post, video | M2 or M4 15 s | 10 MB cap: 15 s at 4 Mbps video plus 128 kbps audio is about 7.7 MB (house arithmetic) |
| VK Ads video | M1, M2 or M3 15-30 s | 30 s cap, 90 MB cap; key box of M1 sits inside the 10% top and 20% bottom margins (y 285-1248 of 1920; VK needs y 192-1536) |
| VK Клипы, RuTube Shorts | M1 | none; keep the Telegram handle out of the clip for VK Клипы (row 13) |

New stills needed. Sizes marked house rule have no platform figure.

| Still | Size | Basis |
|---|---|---|
| Telegram post image, single | 1080x1350 (M2 frame) or 1080x1080 (M4 frame), under 10 MB | Bot API limits only (row 4); house rule |
| Telegram Ads image | 1080x1080 (house rule) | secondary: 640 px wide minimum, JPEG or PNG, 5 MB |
| Bot description picture | 1280x720 (16:9, house rule), test in BotFather preview | size not stated (row 5) |
| Bot profile photo | 640x640 PNG or JPG, subject in the central 70% for a circle crop (house rule) | size not stated (row 5) |
| Channel story still | 1080x1920 | Bot API (row 7) |
| Yandex Direct image | 1080x607 (16:9) and 1080x1080 (1:1), under 4 MB | row 8 |
| VK Ads image | 1080x607, 1080x1350, 600x600 or larger, JPG or PNG under 5 MB, text under 20% of the area | row 11 |

The bot's own screenshots (a real bot reply, a search result) are faux product UI from the repo's design skills: use the Telegram chat look, not the Telegram logo (T1 bars misuse of the Telegram logo and assets).

## Part C. What works

### Platform-published or measured

| Claim | Source and kind | Sample and caveat |
|---|---|---|
| Native channel posts with up to 400 characters have the highest CTR | Yandex B2B (Y6), Yandex data | no sample or period stated |
| Emoji, paragraphs, bold or italic help a post stand out and "increase CTR"; up to 10 cards can carry numbers, facts or steps | Y6, platform guidance | no figures given |
| Average CPC 92 RUB and CTR 0.23% | Y6, Yandex benchmark | industry and period not stated in the saved text |
| Telegram Ads text is capped at 160 characters and bans hype, superlatives and personal-trait questions | T1, Telegram policy | policy, not performance data |
| Concrete numbers in the offer; one exclamation mark; up to 10 emoji; 13 button-label options; test 5-10 variants | eLama, 2024-11-03 (X2), agency practice | secondary; no results given |
| Imperative "ты" ("подписывайся", "жми") is a moderation risk | eLama (X2) | secondary; the Telegram policy page (T1) has no such rule, so this is the agency's experience, not Telegram's text |

I found no measured study on showing a bot's output versus describing it, nor numbers on first line, emoji count or CTA wording for Telegram bot ads. Opinion below is not evidence.

### What follows for this repo (read from the sources above)

- **Length.** Keep a bought channel post at or under 400 characters (Yandex's best-CTR band); a Telegram Ads text must fit 160 including spaces, so write it first and expand later.
- **Claims.** No unsupported superlatives such as "лучший" or "самые высокие" (T1); no "быстрый заработок" (V3); no guaranteed result. State what the bot does and a checkable number (for example how many sources it searches), only if it is true.
- **Question hooks.** Avoid questions about the reader's personal situation in Telegram Ads text (T1 personal-trait question rule, my reading). Statements of function are safer: "Бот присылает сводку новостей раз в день".
- **Emoji, caps, format.** Telegram Ads: few or none, no bullets or line breaks. Yandex Direct: up to 5 emoji in a messenger post, no ALL-CAPS words in text-graphic ads. VK: none.
- **Show or tell (opinion, labelled).** A 15 s video or one image of a real bot reply (a typical result card) shows the output; it uses material the repo already has and avoids claims. A plain description of features is what the policy allows in 160 characters. Test both; no figures decide it.
- **CTA.** Use the platform button ("Перейти", "Открыть", "Подписаться" in Direct) and link to the bot with a start parameter per campaign (`?start=tg_post1`) so each placement is counted separately (row 6).

### Disclosure and platform marks

- AI-generated images or voice in a Telegram post or Telegram Ads creative: Telegram's policy page states no AI-label rule. Yandex and VK rules on AI labels: not researched.
- The Telegram logo and assets must not be misused (T1, third-party rights). A faux chat screen drawn with plain shapes and no Telegram wordmark avoids this.
- Do not name a competitor in the creative; T1 bars comparing your brand with a different one.

### Russian copy conventions (opinion unless cited)

- **ты or вы.** No official source gives a rule. Use "вы" in ads and store-front text; it matches the neutral tone eLama says Telegram moderation expects. Use the bot's own voice in "ты" only if the bot already does, and never in imperative form inside an ad (X2, secondary).

## Part D. Pre-publish checklist

Reject on any failed line and say which. Video files also pass Part D of `creative-specs.md`.

### Telegram post (own or bought channel)

1. **Text length.** Without media at most 4096; with media at most 1024 (caption). Count: `uv run python -I -c "import sys;print(len(sys.stdin.read().rstrip('\n')))" < post.txt`. Telegram's counting unit (UTF-16 or code points) is not stated; keep a margin of 30.
2. **Size of media.** Photo under 10 MB, width plus height at most 10000; video under 50 MB if sent by bot. Check: `ffprobe -v error -show_entries stream=width,height,duration:format=size -of default=nw=1 FILE`.
3. **First line** says what the bot does, in the first 60 characters, because the feed preview cuts the rest (house rule; crop not stated).
4. **Link.** One link to the bot with a start parameter under 64 characters; decide the link preview (large media, above text, or off) in the sender's settings and look at the result.
5. **Buttons.** Inline button label set; the button URL is the same link.
6. **Phone check.** Open the post on a phone with the app's default font size; text readable, image not cropped over the key content.
7. **Marking.** The post carries an advertising label and erid if the placement is bought: confirm with the seller (not verified, see Part A notes).

### Bot store front

1. **Name** at most 64 characters, **about** at most 120, **description** at most 512; count each with the command above.
2. **Description** says what the bot does and the first step, with no claim about income or guaranteed results.
3. **Description picture or video** set in BotFather; look at the preview in a fresh chat with the bot (size not stated, row 5).
4. **Profile photo** reads at list size: open the chat list on a phone and check it is recognisable.
5. **Commands** listed with `/setcommands` or `setMyCommands`: at most 100, each command 1-32 and each description 1-256.
6. **Localisation.** Description and about can be localised per language (T5); set the Russian version as the default for Russian traffic.
7. **Link preview.** Paste `t.me/<bot>?start=<param>` into a chat and look at the card; what Telegram shows is not stated, so the screenshot is the record.

### Telegram Ads creative

1. **Text at most 160 characters incl. spaces**; same command as above, limit 160.
2. **No** line breaks, bullets, numbering, superlatives, shortening, personal-trait questions, get-rich offers, excessive caps or emoji (T1).
3. **One link in the text at most**, equal in destination to the URL field; bot link may carry a start parameter; no shortener.
4. **Destination live:** the bot has a profile photo, an about text and a description; a channel has a post from the last 2 weeks.
5. **Media**, if used: read the live form's limits first; secondary figures are image at least 640 px wide under 5 MB, video MP4 16:9 3-60 s under 20 MB. Media costs more per impression (secondary).
6. **Claim check.** Every number in the text is true on the bot's description; nothing implies a guaranteed result.
7. **Logo and marks.** No Telegram logo or assets (T1, third-party rights rule).
8. **Hand-off note.** Placement, text with character count, file names, start parameter, and which rows of Part A are "not verified" for this placement (row 2, row 3 Mini Apps, marking).
