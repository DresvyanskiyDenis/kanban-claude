---
name: storyline
description: "Write a deck's storyline before any slide: briefing, the one question, the arc in prose, a slide outline with one message per slide, vocabulary and a provenance table that separates findings from inferences. Load only when the owner or the card asks for a storyline, a narrative or a talk outline; a deck request alone does not call for one."
---

# Storyline

A storyline is the argument of a deck written as a document, before any slide exists. It is
opt-in: build one only when asked. When asked, it is the plan the slides follow.

You may deviate from this method when the material calls for it. Name every deviation in the
"Decisions taken while drafting" section, with the reason.

## Rules for every claim

- **So what?** Each slide's message is one sentence that says what changes for this audience. A
  topic ("Data quality") is not a message; "Four teams write into the corpus and none maintains
  it, so answers age by the month" is.
- **Evidence before abstraction.** Show the number, the screenshot, the quote, the failed case;
  then name the pattern. Never open on a framework the room has to take on trust.
- **The room's reality first.** Start from what this audience sees in its own work, in its own
  words, not from the presenter's model of it.
- **Finding or inference.** Every claim is marked F (measured, sourced) or I (reasoned from
  findings). An inference is allowed; an inference presented as a finding is not.

## The document

Write `storyline.md` next to the deck folder, in this order:

1. **Briefing.** Audience (who, what they already know, what they fear), occasion and time slot,
   the one job of the deck (what the room knows or decides at the end), the stance in one line,
   and what the deck is not (topics it will not cover).
2. **The one question** the deck answers, as the audience would ask it.
3. **The arc, in prose**, one paragraph per move: the room's reality → the mechanism behind it →
   the one picture that makes it visible → what changes → the turn → the ask. Prose first: an
   arc that does not read as a paragraph will not hold as slides.
4. **Slide outline**: `# | archetype | section | message (one sentence) | beats (reveals) | picture`.
   Archetypes are the starter's (`cover`, `opener`, `rows`, `data`, `split`, `table`, `code`,
   `statement`, `picture`, `close`). One message per slide.
5. **Timing**: minutes per slide, summing to the slot with a margin.
6. **Vocabulary**: `source term | audience term | word on the slide | note`. The slide uses the
   audience's word.
7. **Provenance**: `slide | claim | source | F/I | caveat for the notes`. Every number on a slide
   has a row.
8. **Open points**: what is undecided, whether the deck shows or omits it, and how the deck
   avoids deciding it on the owner's behalf.
9. **Omissions**: what was left out on purpose, and why.
10. **Decisions taken while drafting**: each deviation from the source material or from this
    method, with the reason.

On a revision, add **Regeneration diff**: what changed since the last version and why. On
handover, add **Handover**: what the presenter must check before presenting (dates, numbers that
age, names).

## From storyline to deck

The outline maps one row to one slide: the message becomes the headline, the beats become
`data-r` reveals, the caveat column becomes the slide's notes. Build the deck with
`kc-deck:presentation`.
