# Provenance

- Source: https://github.com/coreyhaines31/marketingskills (folder `skills/ad-creative`)
- Commit: 1f837447b20bb6f0e72d87b80ece1c221c362c7d
- Installed: 2026-11-14, by hand (shallow clone, reviewed, six skill folders copied; marketplace plugin not used)
- Licence: MIT, Copyright (c) 2025 Corey Haines (`LICENSE`, copied from the repo root).
- Runtime dependencies: none. Markdown (plus `evals/evals.json`, inert test data). English-language skills.
- Credentials and env vars: none. Reads `.agents/product-marketing.md` (or `.claude/product-marketing.md`) if it exists; it does not exist in this repo and the `product-marketing` skill is not installed, so the skill falls back to asking questions.
- Sponsorship: the upstream repo is funded by disclosed partners (`partners.json`, `tools/PARTNERS.md`), not copied. A grep over all six folders for partner, sponsor and referral-link text found only the ad-creative footer quoted under `ad-creative`.
- Removed: the closing `## Tool Integrations` section of `SKILL.md`. Reason: a promotional footer for the maintainer's own product (an affiliate-style `?ref=marketingskills` link) and instructions to run the repo's ad-platform CLIs, including `google-ads campaigns create`, which are write and spend paths this repo does not have and does not want. Quoted in full:

````
## Tool Integrations

For pulling performance data and managing campaigns, see the [tools registry](https://github.com/coreyhaines31/marketingskills/blob/main/tools/REGISTRY.md).

| Platform | Pull Performance Data | Manage Campaigns | Guide |
|----------|:---------------------:|:----------------:|-------|
| **Google Ads** | `google-ads campaigns list`, `google-ads reports get` | `google-ads campaigns create` | [google-ads.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/google-ads.md) |
| **Meta Ads** | `meta-ads insights get` | `meta-ads campaigns list` | [meta-ads.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/meta-ads.md) |
| **LinkedIn Ads** | `linkedin-ads analytics get` | `linkedin-ads campaigns list` | [linkedin-ads.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/linkedin-ads.md) |
| **TikTok Ads** | `tiktok-ads reports get` | `tiktok-ads campaigns list` | [tiktok-ads.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/tiktok-ads.md) |

### Workflow: Pull Data, Analyze, Generate

```bash
# 1. Pull recent ad performance
node tools/clis/google-ads.js reports get --type ad_performance --date-range last_30_days

# 2. Analyze output (identify top/bottom performers)
# 3. Feed winning patterns into this skill
# 4. Generate new variations
# 5. Upload to platform
```

> **Skip the plumbing.** Step 1 is the hard part to run yourself — the Google
> Ads (or Meta / LinkedIn / TikTok) API, OAuth, and a reporting query per
> account, repeated every time. [Magister](https://magistermarketing.com?ref=marketingskills)
> is an autonomous marketing agent that runs on these exact skills and pulls
> ad performance natively: its agent reads your accounts through typed,
> approval-gated integrations with no setup, then applies this skill to the
> result. If you're wiring these pulls up by hand, it's worth a look.>
> *Disclosure: Magister is built by Corey Haines, who maintains this repository.*
> To run the pull yourself instead, use the repo's ad platform CLIs (setup in
> [tools/SETUP.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/SETUP.md)),
> or a reporting connector such as Supermetrics or Coupler.
````
- Review notes: `SKILL.md` read; the twelve references, `evals/evals.json` and `assets/creative-review-template.html` grepped and skimmed. The HTML template has two inline scripts (JSON data block and renderer), no external URLs, no `fetch`, no storage. `references/generative-tools.md` shows `curl` calls to Gemini and ElevenLabs with `$GEMINI_API_KEY` and `$ELEVENLABS_API_KEY`, and `npx create-video@latest` / `npx remotion render`: documentation only, nothing was run.
- Spend rule: generation with paid APIs (about USD 3-6 per finished video, per `SKILL.md`) and any ad upload need the owner's OK for that specific action (`agents/marketer.md`, Safety). No API keys are configured.
- Known limits: English-language, Google/Meta/LinkedIn/TikTok oriented; says nothing about VK Ads, Yandex Direct or Telegram Ads. `references/imessage-video-ads.md` describes fake-native chat ads; the file itself says to run them only as labelled paid placements, and Russian advertising law on marking ads (erid) is not covered.
