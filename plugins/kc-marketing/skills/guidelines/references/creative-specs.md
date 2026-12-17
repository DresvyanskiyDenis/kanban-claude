# Creative specs: what a finished asset must look like per placement

This file says what a rendered video or image must look like for each place the repo's output is published, and what evidence exists on short product-video structure. Research date: 2026-11-13. Specs change; re-check every figure against the linked page before a paid campaign, because a wrong number costs a re-render or a rejected ad.

For Telegram (ads, channel posts, bot store front) and Russian platforms (Yandex Direct, VK Ads, RuTube, VK Клипы) see `creative-specs-telegram-ru.md`.

Status codes used below. **V**: every figure in the row comes from an official page fetched on the research date (fields the page does not state are marked "not stated"). **P**: partly official, the gaps are named. **N**: not verified; the official page was unreachable and any number given is labelled secondary. "House rule" means my derivation from the figures, not a platform statement.

## Part A. Technical specs per placement

Safe-zone figures are in the notes after the table. Row numbers match the notes.

| # | Placement | Aspect (recommended first) | Resolution | Duration | Max file size | Container / codec / fps / audio | Captions | Status | Src |
|---|---|---|---|---|---|---|---|---|---|
| 1 | YouTube, standard | 16:9; vertical and square accepted, player pads | 1920x1080 for 1080p (ladder topped by 1920x1080) | up to 12 h; 15 min until account verified | 256 GB or 12 h, whichever is less | MP4, no edit lists, moov first; H.264 High, 4:2:0, closed GOP; 24-60 fps native; AAC-LC 48 kHz stereo 384 kbps; 1080p SDR 8 Mbps (<=30 fps) or 12 Mbps (48-60); BT.709 | file upload not fetched | V | S1 S2 S3 |
| 2 | YouTube Shorts, organic | vertical (ratio not stated) | max 1080p; thumbnail 2160x3840 recommended, min 640 px | up to 3 min | not stated | not stated for Shorts; use row 1 | not fetched | P | S4 S5 |
| 3 | TikTok, organic | 9:16 (no in-app page reached) | API: 360 to 4096 px per side | API: up to 10 min; in-app limit varies by account, not verified | API: 4 GB | API: MP4 recommended, WebM/MOV ok; H.264 recommended (H.265, VP8, VP9 ok); 23-60 fps | not verified | N | S6 |
| 4 | TikTok, ads (non-Spark) | 9:16 recommended; 16:9; 1:1 | min 540x960 (9:16), 960x540 (16:9), 640x640 (1:1) | up to 10 min, no min stated | 500 MB | .mp4 .mov .mpeg .3gp .avi; bitrate >=516 kbps; fps, codec, audio not stated. Spark Ads: .mp4/.mov, no other limits stated | on-screen text guidance only (S25) | P | S7 |
| 5 | Instagram Reels, organic | 1.91:1 to 9:16 accepted | min 720 px; cover 420x654 | max not stated on page | not stated | min 30 fps | not fetched | P | S8 |
| 6 | Instagram Reels, ads | 9:16 | 1440x2560; min width 250 px (<30 s), 500 px (>=30 s) | page: 0 s to 15 min; Ads API doc: 3-60 s | 4 GB; Ads API doc: 2.3 GB | MP4/MOV; H.264, square pixels, fixed fps, progressive; stereo AAC >=128 kbps | optional, recommended; sound "strongly recommended" | V | S9 S10 |
| 7 | Instagram Feed, ads | pages disagree: 4:5 at 1440x1800 (de locale) vs 9:16 at 1080x1920 (en_US); API doc: 1:1 recommended, 1.91:1 to 4:5 accepted | as left; min width 250 px | 1 s to 60 min | 4 GB | as row 6 | optional, recommended | V (conflict) | S11 S10 |
| 8 | Instagram and Facebook Stories, ads | 9:16 | 1440x2560; min width 250 px | IG 1 s to 60 min; FB 1 s to 3 min | 4 GB | as row 6 | optional, recommended | V | S12 S13 |
| 9 | Facebook Feed, ads | 4:5 | 1440x1800; min 120x120 | 1 s to 241 min | 4 GB | as row 6 | optional, recommended | V | S14 |
| 10 | Facebook Reels, ads | 9:16 | 1440x2560 | no maximum | 4 GB | as row 6 | optional; sound "strongly recommended"; no auto-captioning | V | S15 |
| 11 | Meta organic: Facebook Feed/Reels, Instagram Feed/Stories | not verified | not verified | not verified | not verified | not verified | not verified | N | none |
| 12 | X, organic | web 1:2.39 to 2.39:1; API 1:3 to 3:1; recommended 16:9 or 1:1 | web max 1920x1200, min 32x32; API max 1280x1024; recommended 1280x720, 720x1280 | free: 140 s; Premium up to 4 h at 1080p | free 512 MB; Premium 16 GB | H.264 High; 30 or 60 fps (web max 40, API max 60); bitrate <=25 Mbps, >=5 Mbps recommended; AAC-LC >=128 kbps | not fetched | P (archived) | S16 S17 |
| 13 | X, ads | vertical video ads 9:16 (720x1280 min, 1080x1920 max); standalone 16:9 or 1:1 | 1920x1080 or 1200x1200 recommended | <=15 s recommended, up to 2:20 | 1 GB; keep under 30 MB advised | MP4/MOV; H.264 Baseline/Main/High 4:2:0; 29.97/30 fps, up to 60; AAC-LC; 6-10 Mbps at 1080p; loops under 60 s | closed captions or text overlay "strongly recommended" | P (archived) | S18 |
| 14 | LinkedIn, organic video | 1:2.4 to 2.4:1 | 256x144 to 4096x2304 | Pages: 3 s to 10 min; personal posts 10 min mobile, 15 min desktop (search snippet only) | 5 GB (min 75 KB) | MP4 and others; H.264, VP8, VP9; 10-60 fps; 192 kbps to 30 Mbps. AVI/MOV no longer supported | SRT not on page | P | S19 |
| 15 | LinkedIn, video ads | 4:5 recommended; 16:9, 1:1, 9:16 | 4:5 720x900 (360x450 to 1080x1350); 9:16 720x1280 (360x640 to 1080x1920); 16:9 1920x1080 (640x360 to 1920x1080); 1:1 360 to 1920 per side | 3 s to 30 min; 15-30 s recommended; in-stream up to 90 s | 75 KB to 500 MB | MP4; H.264 or VP8; "less than 30 FPS"; AAC or MPEG4 audio; thumbnail JPG/PNG <=2 MB; ProRes not supported | SRT only, plain text, no formatting | V | S20 |
| 16 | Reddit, video ads | 4:3, 16:9, 1:1, 3:4, 4:5 listed; no 9:16 listed | 1920x1080, 1440x1080, 1200x1200, 900x1200, 1200x1500 | 2 s to 15 min; 5-30 s recommended | 1 GB | MP4/MOV, no ProRes; <=30 fps; codec, bitrate, audio not stated | not stated | P (pages disagree) | S21 S22 |
| 17 | Product Hunt | gallery about 5:3 (1270x760 is my arithmetic); logo 1:1 | gallery 1270x760 recommended, 1+ required, 3+ suggested; logo 240x240 | video added by link only, no limits stated | logo <=2 MB | logo JPG/PNG/GIF, GIF plays on hover only | n/a | V | S23 |
| 18 | Google Ads, Performance Max | images 1.91:1, 1:1 (4+ each, up to 20), 4:5 optional; logos 1:1, 4:1 optional; video 16:9, 1:1, 9:16 | 1200x628 (min 600x314); 1200x1200 (min 300x300); 960x1200 (min 480x600); logo 1200x1200 (min 128x128), 1200x300 | video >=10 s; 1 to 15 videos, one per orientation advised | images <=5120 KB, .jpg/.png | video size, codec, fps not stated. Text: headlines 3-15 x 30 chars (one <=15); long headlines 1-5 x 90; descriptions 2-5 x 90; business name <=25 | n/a | V | S24 |
| 19 | Google Ads, YouTube video and Demand Gen | 16:9 1920x1080, 9:16 1080x1920, 1:1 1080x1080; Demand Gen video also 4:5 | as left; Demand Gen images 1200x628, 1200x1200, 960x1200 | action: >=10 s; reach: 15 s, bumper 5-6 s, Shorts 6-60 s; skippable no max (<3 min advised); non-skippable <=60 s; Demand Gen 10-60 s | files <256 GB; thumbnail 1280x720 <=2 MB | Demand Gen text: headlines 1-5 x 40, descriptions 1-5 x 90 | n/a | V | S26 S27 S28 |
| 20 | Microsoft Advertising | not verified | official snippet: audience-ad images 1200x628 recommended, min 703x368 | not verified | not verified | not verified | not verified | N | S29 |
| 21 | Apple App Store | portrait or landscape | preview: 886x1920 portrait or 1920x886 landscape (Dynamic Island / Face ID iPhones), iPad 13" 1200x1600; poster frame at 5 s. Screenshots: 1-10 per size, iPhone 1179x2556 or 1206x2622, iPad 13" 2064x2752 or 2048x2732 | preview 15-30 s, up to 3 per size and language | preview 500 MB | .mov/.m4v/.mp4; H.264 10-12 Mbps, High L4.0, <=30 fps; stereo AAC 256 kbps 44.1/48 kHz. Screenshots JPEG/PNG, no alpha | n/a | V | S30 S31 |
| 22 | Google Play | icon 1:1; feature graphic 1024x500; screenshots long side <=2x short side | icon 512x512 PNG <=1024 KB; screenshots 320-3840 px, 2-8 per device type (4+ at 1080 px advised for apps) | preview video is a YouTube URL; first 30 s may autoplay muted | feature graphic 1024x500, no alpha | YouTube: public or unlisted, ads off, not age-restricted, embeddable | n/a | V | S32 |
| 23 | Landing-page hero video | house rule (see notes) | house rule | house rule | house rule | autoplay needs muted or no audio track, plus playsinline | n/a | P (house rules) | S33 S34 S35 |
| 24 | Open Graph and X card image | X summary_large_image 2:1; OG image not specified by ogp.me | X: min 300x157, max 4096x4096; Facebook: 1080 px wide advised | n/a | X: under 5 MB; JPG/PNG/WEBP/GIF (first frame) | og:title, og:type, og:image, og:url required; set og:image:width/height/type/alt; image cached by URL | n/a | P (X page archived) | S36 S37 S38 |
| 25 | Telegram channel post | not stated | not stated | video note up to 1 min | bots 50 MB (2000 MB on a local Bot API server); app uploads 2 GB, 4 GB Premium | MPEG-4 video; streaming flag exists; caption 0-1024 chars | burn in; no subtitle file in the API | P | S39 S40 |

Count: V = rows 1, 6, 7, 8, 9, 10, 15, 17, 18, 19, 21, 22 (12 of 25). P = rows 2, 4, 5, 12, 13, 14, 16, 23, 24, 25 (10). N = rows 3, 11, 20 (3).

### Notes

- **Meta safe zone (verified).** The Instagram Reels, Instagram Stories and Facebook Stories ad pages all say to leave about 14% of the top, 35% of the bottom and 6% on each side free of text, logos and key elements. On 1080x1920 that is 269 px top, 672 px bottom (content ends at y=1248), 65 px each side. The Facebook Reels ad page links its own safe-zone article, which could not be read; the same numbers are assumed to apply.
- **TikTok safe zone (not verified).** The official ads page gives only downloadable template files (standard, with anchor, Arabic), no numbers. Secondary vendor pages disagree: 240 top / 660 bottom / 120 sides, versus 220 top / 480 bottom; the right button column is put at roughly 120-185 px. Download the template before a paid run.
- **YouTube Shorts, LinkedIn, X, Reddit safe zones:** not stated on any official page reached. Row 1 note: the YouTube encoding page says its settings are for Content Manager partners; it is the only official encoding page found, so it is used as the reference.
- **Row 6/7 conflict.** Meta's ads guide and the Ads API doc disagree (0 s to 15 min vs 3-60 s; 4 GB vs 2.3 GB; 250 px vs 600 px minimum width). Stay inside both: 3-60 s, under 2.3 GB, at least 600 px wide.
- **Row 7 conflict.** Instagram Feed ads: the same Meta page returned 4:5 at 1440x1800 in one locale and 9:16 at 1080x1920 in another. Both ratios are accepted; Ads Manager previews show which crop applies.
- **Row 12, 13 (X).** business.x.com and help.x.com return 403 (Cloudflare challenge). Figures come from Wayback Machine snapshots of the official pages dated 2025-12-19 (ads), 2026-01-02 (video help) and 2025-12-09 (media API docs); treat as "last known", live page unverified.
- **Row 15 (LinkedIn ads).** The page literally says "less than 30 FPS". Meta wants 30 fps and Reels organic asks for at least 30. A 30 fps master may be rejected on LinkedIn; the fallback is a 29.97 re-encode. Not tested.
- **Row 16 (Reddit).** The video-ad page says thumbnail JPG/PNG/GIF up to 3 MB, the unit-specs page says 400x300 up to 500 KB. Stay under 500 KB at 400x300.
- **Row 19.** In-stream skippable and non-skippable aspect ratios are not stated on the Google page.
- **Row 21 (Apple).** The preview must be rendered to the exact accepted size, 886x1920 for current iPhones. If the UI is identical across sizes, supply only the highest required resolution. Apple's marketing guidelines also restrict how Apple devices and the App Store badge may appear (Part C).
- **Row 23, hero video (house rules, no platform spec).** MP4 H.264 plus WebM, `<video autoplay muted loop playsinline>`, no audio track, poster image, under about 1.5 MB for a hero and under 4 MB hard cap, 720p to 1080p, 10-15 s loop. The MB figures are my budget, not a source: web.dev's own example shows GIF 3.7 MB vs MP4 551 KB vs WebM 341 KB. Autoplay evidence: muted autoplay is always allowed in Chrome (S34); iOS allows autoplay for muted video or video without audio tracks and needs `playsinline` for inline play (S35); MDN gives the same pattern (S33).
- **Row 24, OG image (house rule).** No fetched official page states 1200x630. Use 1200x630 PNG/JPEG under 1 MB with key content in the central 1200x600 so the X 2:1 crop loses nothing. Facebook caches by URL: change the URL to refresh.
- **Row 25.** Telegram publishes no resolution or codec guidance for channel posts. Use the master from Part B; set `supports_streaming` when posting through the Bot API.
- **Microsoft Advertising (row 20).** help.ads.microsoft.com and about.ads.microsoft.com returned no content. The learn.microsoft.com page that loads (Xandr/Invest, hosted video up to 1.8 GB, at least 2500 kbps, at least 1280x720) is a DSP product and is not Microsoft Advertising's spec.

### Ad text limits that constrain on-screen copy and the end card

These are the character limits stated on the pages above; they set how long a headline or CTA can be in the platform fields next to the video.

- Google Shorts ads: headline 40 characters, description 90 (S28). Performance Max: headline 30, long headline 90, description 90, business name 25 (S24). Demand Gen: headline 40, description 90 (S27). Google in-feed video: headline 2 x 40, description 2 x 35 (S26).
- Meta: Instagram Reels primary text 44; Instagram Feed primary text 125; Facebook Feed primary text 50-150 and headline 27; Facebook Reels primary text 40 and headline 55 (S9, S11, S14, S15).
- Reddit: headline 300 characters accepted, 100 recommended, and 80 is the safer cut-off for the mobile feed (S21, S22; the last two figures are the pages' guidance, the cut-off is mine).
- Product Hunt: name 40, tagline 60, description 500, up to 3 topics, first comment 5,000 (S23).
- Telegram: video caption 0-1024 characters (S39).
- TikTok, X, LinkedIn: no limit found on the pages fetched: not verified.

### Key-content box per ratio (house rule, derived in Part B)

| Render | Frame | Key content inside |
|---|---|---|
| M1 | 1080x1920 | x 97-900, y 285-1248 |
| M2 | 1080x1350 | x 97-900, y 80-1270 if laid out separately; a straight crop of M1 would put the box at y 0-963, against the top edge, so do not crop |
| M3 | 1920x1080 | re-laid-out; keep a 5% margin (96 px sides, 54 px top and bottom), no platform margin figure exists |
| M4 | 1080x1080 | re-laid-out; keep a 6% margin (65 px) all round |
| A1 | 886x1920 | full width; keep y 269-1248 and x 40-846 (my margin, no Apple figure) |

### Sources

S1 https://support.google.com/youtube/answer/1722171 | S2 https://support.google.com/youtube/answer/6375112 | S3 https://support.google.com/youtube/answer/71673 | S4 https://support.google.com/youtube/answer/10059070 | S5 https://support.google.com/youtube/answer/72431 | S6 https://developers.tiktok.com/doc/content-posting-api-media-transfer-guide | S7 https://ads.tiktok.com/help/article/video-ads-specifications | S8 https://help.instagram.com/1038071743007909 | S9 https://www.facebook.com/business/ads-guide/update/video/instagram-reels | S10 https://developers.facebook.com/documentation/ads-commerce/instagram/ads-api/reference/media-requirements | S11 https://www.facebook.com/business/ads-guide/update/video/instagram-feed | S12 https://www.facebook.com/business/ads-guide/update/video/instagram-story | S13 https://www.facebook.com/business/ads-guide/update/video/facebook-story | S14 https://www.facebook.com/business/ads-guide/update/video/facebook-feed | S15 https://www.facebook.com/business/ads-guide/update/video/facebook-facebook-reels | S16 Wayback snapshot of the X video help page, 2026-01-02 (URL not recorded) | S17 Wayback snapshot of the X API media best-practices page, 2025-12-09 | S18 Wayback snapshot of https://business.x.com/en/help/campaign-setup/creative-ad-specifications, 2025-12-19 | S19 https://www.linkedin.com/help/linkedin/answer/a1311816 | S20 https://www.linkedin.com/help/lms/answer/a424737 | S21 https://business.reddithelp.com/articles/Knowledge/video-ad-specifications | S22 https://business.reddithelp.com/articles/Knowledge/Reddit-Ad-Unit-Specifications | S23 https://help.producthunt.com/en/articles/17834537-4-build-your-product-page | S24 https://support.google.com/google-ads/answer/17091269 | S25 https://ads.tiktok.com/resources/help/article/creative-best-practices | S26 https://support.google.com/google-ads/answer/17091270 | S27 https://support.google.com/google-ads/answer/17091672 | S28 https://support.google.com/google-ads/answer/16041697 | S29 Microsoft Advertising search snippet (URL not recorded) | S30 https://developer.apple.com/help/app-store-connect/reference/app-preview-specifications | S31 https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications | S32 https://support.google.com/googleplay/android-developer/answer/9866151 | S33 https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay | S34 https://developer.chrome.com/blog/autoplay | S35 https://webkit.org/blog/6784/new-video-policies-for-ios/ | S36 https://ogp.me/ | S37 https://developers.facebook.com/docs/sharing/webmasters/ and https://developers.facebook.com/docs/sharing/best-practices/ | S38 Wayback snapshot of https://developer.x.com/en/docs/x-for-websites/cards/overview/summary-card-with-large-image, 2026-01-12 | S39 https://core.telegram.org/bots/api | S40 https://telegram.org/faq

## Part B. Render matrix

Constraints that decide the set: LinkedIn caps 9:16 at 1080x1920 and 4:5 at 1080x1350, so Meta's 1440-wide recommendation cannot be the shared master (Meta accepts 1080 wide: Instagram Feed ad page lists 1080x1920, minimum width 250 px). Frame rate: Reels organic needs at least 30; Reddit and Apple allow at most 30; X wants 29.97 or 30. Reddit's list has no 9:16. Apple needs its own 886x1920 file. PMax and Demand Gen want one video per orientation (16:9, 1:1, 9:16) of at least 10 s.

| Render | Size | Serves | Duration |
|---|---|---|---|
| M1 vertical master | 1080x1920 (9:16) | Shorts, TikTok organic and ads, Reels organic and ads, IG/FB Stories ads, X vertical video ads, LinkedIn 9:16, PMax and Demand Gen vertical, Shorts ads, Telegram | 15 s and 30 s cuts |
| M2 portrait feed | 1080x1350 (4:5) | Instagram and Facebook Feed ads, LinkedIn feed ads, Reddit mobile (accepts 4:5; its listed 1200x1500 is the same ratio), Demand Gen 4:5 | 15 s and 30 s |
| M3 landscape | 1920x1080 (16:9) | YouTube standard, YouTube in-stream/in-feed ads, X standalone, LinkedIn, Reddit desktop, PMax and Demand Gen horizontal, Product Hunt video link, landing page, Open Graph still | 30 s, plus 6 s bumper if a YouTube bumper is bought |
| M4 square (conditional) | 1080x1080 (1:1) | PMax and Demand Gen square, X 1:1, Reddit 1:1 | 15 s; render only when a Google or X campaign is bought |
| A1 App Store preview | 886x1920 (accepted size) | Apple App Store only | 15-30 s |
| H1 hero loop | 1280x720 or 1080x1080 | landing page | 10-15 s, no audio |

Common encode for M1-M4: H.264 High, yuv420p, `-movflags +faststart`, fixed 30 fps, progressive, square pixels, no edit lists, BT.709 tags; AAC-LC stereo 48 kHz 256 kbps (satisfies Meta 128 kbps+, X, YouTube 128 kbps+ and Apple 256 kbps); video 8-10 Mbps (YouTube 8 Mbps at 1080p, X 6-10 Mbps, Apple 10-12 Mbps). Keep the X cut under 30 MB (X advice): a 15 s cut at 8 Mbps is about 15 MB. Keep an audio track even if the film is silent (house rule: Meta and Apple list audio; the hero loop is the exception).

Master encode (tested with ffmpeg, output checked with the Part D commands: High profile, 30/1 fps for both rate fields, bt709, AAC-LC stereo 48000 Hz, moov before mdat). `IN` is the HyperFrames render, `OUT` the delivery file:

```
ffmpeg -i IN -c:v libx264 -profile:v high -pix_fmt yuv420p -r 30 -fps_mode cfr \
  -b:v 10M -maxrate 10M -bufsize 20M -g 60 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart OUT.mp4
```

Hero loop (H1): the same video flags with `-an` and a lower `-b:v` (for example 2M) in place of the audio flags. For the X cut, lower `-b:v` until the file is under 30 MB.

Duration bands: 6 s hook-only (bumper); 15 s (X recommends 15 s or less, Reddit and LinkedIn recommend 5-30 and 15-30, PMax needs 10 or more); 30 s (Apple's maximum, Reels and Stories ads, YouTube). Build one 30 s timeline whose first 15 s is a complete film, so the 15 s cut is a trim, not a re-edit. Frame rate is 30 fps everywhere; 29.97 only as a LinkedIn fallback.

### Design consequence for composition

- **Key box (house rule, derived).** In 1080x1920, keep every text block, logo, price and product detail inside x 97 to 900 and y 285 to 1248 (803 x 963 px). Derivation: Meta 14/35/6 leaves x 65-1015, y 269-1248; the 4:5 cut removes the top and bottom 285 px, so y starts at 285; Apple's 886-px column leaves x 97-983; a right-hand button column (TikTok, Reels, Shorts, secondary figures up to about 185 px) cuts x at 900.
- **Crop versus re-layout.** A 4:5 crop of M1 keeps y 285-1635; a 1:1 crop keeps y 420-1500, which clips the key box top. A 16:9 crop of M1 keeps only 607 px of height. A 4:5 crop is possible but leaves the key box flush with the top edge (y 285 maps to 0), so 4:5, 1:1 and 16:9 are all re-laid-out, not cropped. HyperFrames renders at any size, so design the composition with per-ratio layout rules and render each, rather than cropping a file.
- **Backgrounds** bleed to the full frame; only content obeys the key box.
- **Text size.** Minimum 48 px cap height-equivalent (font size about 64 px) at 1080 wide for body captions, 96 px for the hook line (house rule, no source: about 6% and 5% of frame width, readable at phone arm's length). TikTok's guide asks for 5-10 words per second of text, so keep captions short.
- **Sound off.** The film must carry its message without audio: burned-in captions, visible product, logo. Meta says: "communicate clearly without sound, but get better ... with sound on". Burn captions in; upload SRT only where a platform takes it (LinkedIn ads, Meta auto-captions, YouTube) as an addition.

## Part C. Structure of a short product video

### What kind of evidence this is

Evidence quality is low to moderate. Almost all of it is platform-published guidance, built on the platform's own datasets, mostly large consumer brands, correlational, and not specific to small SaaS launches. I found no independent measured study of launch videos for small software products. Treat the items as starting hypotheses to A/B test in the account, not as laws.

### Platform-published or measured

| Claim | Source and kind | Sample and caveat |
|---|---|---|
| Two or more shots in the first 5 s help ad recall and consideration; tight framing on the product or person; open on people if they appear; show the brand or product in the first 5 s; people on screen saying the brand beat voiceover; offers and CTAs as text cards or VO | Google ABCD playbook, https://www.thinkwithgoogle.com/_qs/documents/8472/ABCD_Complete_V7b_HR_1.pdf. Platform guidance built on measured data | Footnotes: Nielsen Neuro n=6,000 ads (2013-2016); Google/Ipsos n=5,000 TrueView ads, 11 verticals (2018); Kantar meta-analysis, over 15,000 ads (2018). Correlational, YouTube in-stream ads, not shown to transfer to vertical feeds or SaaS |
| Hook in the first 6 s; state the proposition in the first 3 s; 5-10 words per second of on-screen text; 9:16 at 720p or better; feature people; DIY, not over-polished; end with a clear CTA; test creatives that differ a lot; refresh when results decline | TikTok creative best practices, https://ads.tiktok.com/resources/help/article/creative-best-practices. Platform guidance | The page cites no statistics; these are recommendations, not measurements |
| Captions raised average view duration 12%; 41% of Facebook video ads were "basically meaningless without sound"; "early results" say 70% of mobile video watching is with sound on; 7 of 10 advertiser tests showed vertical video lifting brand lift, up to 9 points of ad recall | Meta, https://www.facebook.com/business/news/want-to-better-video-ads-for-mobile-well-show-you-how and https://www.facebook.com/business/news/updated-features-for-video-ads. Platform-published, internal tests | No sample or method stated, no date on the page, footnotes missing; the 10 advertisers is the only count. Likely years old |
| Reels ads with sound and key items in the safe zone had 34.5% lower cost per result than image ads | Meta Reels ads page, Meta Reels ads page (URL not recorded). Platform claim | No method or sample stated |
| Sound in Shorts ads "has been shown to increase conversions by over 20%"; action ads 10-30 s vertical; CTA button appears 3 s in for PMax, App, Demand Gen and 10 s for View/Reach | Google Ads Shorts guide, https://support.google.com/google-ads/answer/16041697. Platform guidance | No method or sample stated |
| 88% of TikTok users say sound is vital (Nielsen, July 2020); 120% awareness lift for sound-on solutions (Kantar, Jan 2021) | TikTok, https://ads.tiktok.com/business/en-US/blog/evolution-of-sound-volume-1. Platform-published research summary | Sample sizes not stated |
| Shorter videos have higher engagement rate (share of the video watched) | Wistia State of Video, https://www.wistia.com/state-of-video. Measured on videos hosted on Wistia (report covers 13 million videos) | Per-length sample not stated; B2B hosted video, not social ads |

Not verified, do not quote: "47% of a video campaign's value comes in the first 3 s, 74% in 10 s" (Meta; appeared only in search summaries, not on the Meta pages fetched); "ads of 21-34 s perform best on TikTok" (search summary of a TikTok page that did not load); "ABCD gives +30% short-term sales" (secondary blog only); Wistia "52% engagement under a minute" (secondary summary).

### What follows for this repo (read from the evidence above)

- **First seconds.** Product on screen in the first 3 s, tight on the screen or UI, two or more cuts in the first 5 s, proposition as text in the first 3 s, brand mark by 5 s. Do not open with a logo animation or title card.
- **Pacing and length.** 15 s as the default ad; 30 s where the platform allows. Completion falls with length (Wistia direction, platform recommendations all in the 10-30 s range); no measured optimum for SaaS exists.
- **On-screen text.** Short lines, sound-off readable; 5-10 words per second is TikTok's ceiling, not a target.
- **Show versus tell.** The platform guidance favours showing the product in use (tight framing, "visuals unique to your brand") and people on screen. The repo has screen recordings and renders; a human presenter would need a person or an AI avatar, which triggers disclosure below.
- **CTA.** Specific, as a text card at the end, plus the platform CTA button for ads. On Google's vertical ads the button appears at 3 s or 10 s depending on campaign type, so the end card must not repeat a different action.
- **Ads versus organic.** Ads carry a CTA button, a landing page and a label; organic needs no CTA button and depends on early retention. TikTok advises an unpolished native look for ads; Meta says a sound-on Reels ad outperformed image ads on cost per result (their claim). Reddit's own pages give no creative guidance in what was fetched.

### Practitioner opinion (kept short, not evidence)

- Problem, demo, result, CTA in four beats; open with the result or the surprising screen.
- Kinetic text and fast cuts beat slow fades on feeds; a real face still tends to outperform a render.
- Test three different hooks on the same body before polishing anything.

### Disclosure for AI-generated or synthetic media

| Platform or law | Rule (source) | Applies to this repo when |
|---|---|---|
| YouTube | Creators must disclose altered or synthetic content that "seems realistic": a real person appearing to say or do something they did not, altered footage of a real event or place, a realistic scene that did not occur. No label for non-realistic or fantastical content, "minor" edits (colour, captions, upscaling, AI for scripts, titles, thumbnails), or cloning one's own voice. https://support.google.com/youtube/answer/14328491 | A realistic AI presenter, a realistic AI scene, or a voice imitating a real person. Motion graphics and screen recordings need no label. The page does not address a plain synthetic narrator voice: not stated |
| TikTok ads | Mandatory disclaimer label for "AI-generated, synthetic, or manipulated media", including "images, video, or audio that are completely AI-generated" and real material AI significantly modified; shown below the ad for the whole run. https://ads.tiktok.com/resources/help/article/about-ad-disclaimers-in-tiktok-ads-manager | On a plain reading an AI-generated voice-over counts as AI-generated audio: switch the label on for TikTok ads with TTS or generated music (my reading of the wording; confirm in Ads Manager). TikTok organic labelling page did not load: not verified |
| Meta | Official pages not reached. Secondary reports: Meta labels ads made with its own generative tools automatically; for outside tools, disclosure is expected for photorealistic synthetic people or cloned voices; political, election and social-issue ads must disclose. Treat as not verified; check Ads Manager's disclosure control | Same trigger as YouTube; verify before a Meta spend |
| Google Ads | Misrepresentation policy bans media "altered to deceive, defraud, or mislead". No general AI label rule fetched. https://support.google.com/adspolicy/answer/6020955 | Never alter media to misrepresent product results |
| EU AI Act, Article 50 | Mirror of Regulation (EU) 2024/1689 (artificialintelligenceact.eu, not EUR-Lex): providers of generators must mark outputs machine-readably; deployers of deepfake image, audio or video "shall disclose that the content has been artificially generated or manipulated", softened for evidently artistic, creative, satirical or fictional works; stated as applying from 2 August 2026. https://artificialintelligenceact.eu/article/50/ | Content shown to people in the EU with realistic synthetic persons or voices. The omnibus changes (a later date for provider marking) come from law-firm blogs only: not verified. EUR-Lex was unreachable |
| X, LinkedIn, Reddit, Telegram | Not researched | Not verified |

Practical rule: label when the film contains a realistic synthetic human, a realistic synthetic voice, or a realistic scene that did not happen; the repo's stylised renders, product recordings and obviously animated content do not need it. Keep a note of which tools generated which asset (and whether the file carries C2PA metadata).

### Ad-policy points that reject small advertisers

- **Unsupported or improbable claims.** Google's Misrepresentation policy bars "claims that entice the user with an improbable result" even when the result is possible, offers not available on the destination, hidden full cost, and ads that disguise themselves as non-ads. https://support.google.com/adspolicy/answer/6020955 . Do not write "10x", "guaranteed", or numbers that the landing page cannot show.
- **Before and after.** Meta's personal-health policy: "We do not allow ads to use before-and-after images to display idealized results" (seen via search result of https://www.facebook.com/business/help/2489235377779939; page text not fetched). Relevant to health, appearance, finance products; for ordinary software a before/after UI split is a lower risk but the "improbable result" rule still applies. Meta's general misleading-claims page did not load: not verified.
- **Platform trademarks and badges.** Apple's guidelines (https://developer.apple.com/app-store/marketing/guidelines/): one App Store badge per layout or video, subordinate, and "Don't modify, angle, or animate the App Store badge"; never use the standalone Apple logo; use Apple product images "as is", no 3D renders or simulations of an Apple product, no illustrations of one, no blank screens, no competing devices beside it; do not call it "Apple App Store". An HTML-drawn iPhone frame is a simulation of an Apple product under that list. Google trademark policy: use of a third party's trademark in an ad is restricted in a competitor's ad or when confusing or misleading (https://support.google.com/adspolicy/answer/6118). Meta's and TikTok's rules on using their own logos in ads were not reached: not verified. Google Play badge guidelines: not researched.
- **Implied endorsement or association** with a platform is prohibited by Apple's text above; apply the same caution to Meta, TikTok, X and Google logos in creative.

## Part D. Pre-publish checklist

Run on every rendered file before it goes to the owner. `FILE` is the mp4. Reject on any failed line and say which.

1. **Container, video and size, one call** (single `-show_entries`; entries of different sections are separated by `:` and entries inside a section by `,`, per the ffprobe manual; verified on ffprobe 8.0.1):

```
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,avg_frame_rate,sample_aspect_ratio,color_space:format=format_name,duration,size,bit_rate \
  -of json FILE
```

   - `width`, `height`: equal the target in Part B exactly (1080x1920, 1080x1350, 1920x1080, 1080x1080, 886x1920 for Apple). 
   - `duration`: inside the band for the placement (15 s cut: 14.5-15.5 s; Apple 15.0-30.0 s). Compare to the placement row, not by eye.
   - `codec_name` = h264, `profile` High, `pix_fmt` = yuv420p.
   - `r_frame_rate` equals `avg_frame_rate` and both read 30/1 (fixed frame rate; Meta asks for it). Apple and Reddit cap at 30.
   - `sample_aspect_ratio` = 1:1 (square pixels).
   - `size` (bytes) under the placement cap: X ad under 30 MB advised, Apple 500 MB, LinkedIn ads 500 MB, TikTok ads 500 MB, Meta under 2.3 GB.
   - `bit_rate` plausible (8-10 Mbps for 1080p; TikTok minimum 516 kbps).
   - `color_space` is bt709 or unknown; set the tag at encode time if it is unknown and the file is for YouTube.

2. **Audio stream present.** Exit code is 0 either way; the test is whether the output is empty:

```
ffprobe -v error -select_streams a -show_entries stream=codec_name,channels,sample_rate,bit_rate -of csv=p=0 FILE
```

   Expect `aac,2,48000,...`. Empty output means no audio track: acceptable only for the hero loop (H1).

3. **Fast start (moov before mdat).**

```
ffprobe -v trace FILE 2>&1 | grep -m2 -E "type:'(moov|mdat)'"
```

   The first line must be `moov`. If `mdat` comes first, re-mux with `-movflags +faststart`.

4. **Safe zones.** Extract a frame and draw the key box, then look at it:

```
ffmpeg -ss 2 -i FILE -frames:v 1 -vf "drawbox=x=97:y=285:w=803:h=963:color=red@0.9:t=4" guide.png
```

   For 9:16 files, all text, logo, price and product detail sit inside the red box on the hook, mid and end-card frames (check at 1 s, 7 s and the last second). For other ratios, check against the platform margins in Part A notes. Meta ads: nothing inside the top 14% or bottom 35% or 6% sides.
5. **Sound-off.** Watch the file with the audio muted, or extract frames at 1 s, 5 s, 10 s. The offer, the product and the CTA are readable without sound.
6. **Captions.** Burned-in captions present, at least about 64 px font at 1080 wide, no line over the safe-zone width. Where a platform takes an SRT (LinkedIn ads, YouTube), supply the file as well; LinkedIn needs plain text only.
7. **Disclosure.** Answer yes or no: does the film contain a realistic synthetic person, voice, or scene? Is the audio TTS or generated music in a TikTok ad? If yes, name the label to switch on (TikTok AI-generated content disclaimer, YouTube altered-or-synthetic setting, Meta disclosure control) and add it to the hand-off note. Also check no Apple device simulation or animated App Store badge appears.
8. **Claims and marks.** Every number and result shown in the film is true and visible on the landing page; no platform logo implies endorsement; no competitor trademark in the creative.
9. **Hand-off note.** File name, ratio and duration, which placements it serves, the label decision, anything rated "not verified" in Part A for the target placement (TikTok organic, Meta organic, Microsoft Advertising, X live pages).
