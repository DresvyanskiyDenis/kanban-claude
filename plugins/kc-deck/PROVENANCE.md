# Provenance: kc-deck

| Part | Origin |
| --- | --- |
| `skills/presentation/assets/starter.html` | the author's earlier presentation plugin (its starter deck, kept in the owner's notes): engine, structural variables, mapping block, generic archetypes, print and notes (the slide layer since rewritten for the owner's brand). Its corporate brand pack, embedded fonts, logo footers, brand slide grammar and slide library were removed. Details in `skills/presentation/PROVENANCE.md`. |
| `skills/presentation/references/deck-contract.md` | reconstructed from the starter's comments and the author's notes on that plugin; the original contract document is lost. Its full §7 table is not reconstructed and is marked GAP. |
| `skills/presentation/scripts/`, `tests/`, `package.json` | moved from kc-ui's deck skill (written for this repo) and reworked for the starter's contract. `scripts/extract-pptx.py` and `LICENSE` come from zarazhangrui/frontend-slides (MIT), verbatim. |
| `skills/brand/` | written for this repo. `brands/dresvyanskiy/` is the owner's brand, written from a design spec the owner approved; its fonts are Onest and JetBrains Mono under the SIL OFL 1.1 (licences beside the files). |
| `skills/storyline/` | the method of the owner's own storyline documents, written down as a skill. |
| `agents/presenter.md` | modelled on kc-ui's designer and kc-marketing's marketer roles. |
| `hooks/install-deps.sh` | kc-ui's install hook with the package list changed to `presentation`. |

Not ported: a Typst `document` skill. No Typst template was found in the owner's notes, so there was nothing to port.
