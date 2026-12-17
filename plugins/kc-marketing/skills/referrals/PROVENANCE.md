# Provenance

- Source: https://github.com/coreyhaines31/marketingskills (folder `skills/referrals`)
- Commit: 1f837447b20bb6f0e72d87b80ece1c221c362c7d
- Installed: 2026-11-14, by hand (shallow clone, reviewed, six skill folders copied; marketplace plugin not used)
- Licence: MIT, Copyright (c) 2025 Corey Haines (`LICENSE`, copied from the repo root).
- Runtime dependencies: none. Markdown (plus `evals/evals.json`, inert test data). English-language skills.
- Credentials and env vars: none. Reads `.agents/product-marketing.md` (or `.claude/product-marketing.md`) if it exists; it does not exist in this repo and the `product-marketing` skill is not installed, so the skill falls back to asking questions.
- Sponsorship: the upstream repo is funded by disclosed partners (`partners.json`, `tools/PARTNERS.md`), not copied. A grep over all six folders for partner, sponsor and referral-link text found only the ad-creative footer quoted under `ad-creative`.
- Removed: the `## Tool Integrations` section of `SKILL.md`, a vendor table whose rows link into the upstream repo's partner-funded `tools/integrations/` pages (not copied). Quoted in full:

````
## Tool Integrations

For implementation, see the [tools registry](https://github.com/coreyhaines31/marketingskills/blob/main/tools/REGISTRY.md). Key tools for referral programs:

| Tool | Best For | Guide |
|------|----------|-------|
| **Rewardful** | Stripe-native affiliate programs | [rewardful.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/rewardful.md) |
| **Tolt** | SaaS affiliate programs | [tolt.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/tolt.md) |
| **Mention Me** | Enterprise referral programs | [mention-me.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/mention-me.md) |
| **Dub.co** | Link tracking and attribution | [dub-co.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/dub-co.md) |
| **Stripe** | Payment processing (for commission tracking) | [stripe.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/stripe.md) |
| **Introw** | Channel partner programs with tiers, deal registration, QBRs | [introw.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/introw.md) |
| **PartnerStack** | Enterprise partner and affiliate programs | [partnerstack.md](https://github.com/coreyhaines31/marketingskills/blob/main/tools/integrations/partnerstack.md) |
````
- Left in place: three further links into the upstream `tools/integrations` and `tools/REGISTRY.md` pages (`references/affiliate-programs.md` line 122, `references/review-programs.md` line 91). Plain links, nothing fetches them.
- Review notes: `SKILL.md` and the seven references and `evals/evals.json` grepped and skimmed. The review-program reference forbids sentiment-gated incentives, which is the right default for review campaigns.
- Known limits: Western SaaS framing (Stripe-native affiliates, FTC disclosure). Referral rewards, payouts and any bot mechanic that pays money need the owner's OK; Telegram and VK rules on incentivised actions are not covered.
