---
name: marketing-copy
description: Writes, edits, and audits external-facing copy that sells or presents a company, product, or person in English or Turkish — landing pages, hero sections, about and team pages, product pages, pitch decks, investor emails, press releases, social posts, and store listings. Load `humanizer` alongside this skill; `marketing-copy` adds positioning, proof, AI-trust, and answer-engine citation rules on top of it.
---

# Marketing Copy

External copy fails when teams write slogans before locking down positioning (Dunford; Wynter
2025–2026: 98% of B2B buyers say competing vendors sound alike). Readers also penalize copy they
read as AI-authored, especially emotional appeals (Kirk & Givi 2025). Run this workflow on top of
`humanizer`.

## Workflow

1. **Load the language file** beside this `SKILL.md`: `english.md` or `turkish.md`.
2. **Build a Fact and Positioning Brief before drafting.** Collect from the owner, repo, or real
   user quotes (Voice of Customer; Wiebe):
   - **Competitive alternative:** what the target buyer uses today if this product does not exist.
   - **Unique capability:** one concrete thing this product does that the alternative cannot.
   - **Best-fit reader and category:** who cares most and what single category makes the value
     obvious in five seconds.
   - **Verified proof:** numbers with human-scale units, dates, named builders, links, demos, and
     explicit limits ("designed, not yet built").
   - **Missing facts:** write `[need: <fact>]` and ask the owner. Never invent a metric, customer,
     benchmark, quote, or scene.
3. **Draft for both humans and answer engines:**
   - Lead the hero with one true, concrete thing a non-specialist can picture.
   - State *what it is*, *who it is for*, and *how it differs* within the first screen.
   - Pair every large claim or vision statement with a verified fact on the same screen.
   - Keep voice factual rather than emotionally manipulative; AI-authored emotional warmth triggers
     reader skepticism, whereas factual utility holds trust (Kirk & Givi 2025).
   - Write self-contained, quotable factual passages — exact category definitions, numbers with
     units, named entities, and verifiable links — so both skeptical buyers and AI search engines
     (ChatGPT, Perplexity, AI Overviews; Aggarwal et al. 2024) extract accurate answers.
4. **Run the audit pass.** Run `humanizer` first, then test every sentence against the three-part
   filter (Dry):
   - **Visualizable:** can a non-specialist picture what happens?
   - **Falsifiable:** can a rival's engineer verify whether it is true or false?
   - **Unique (swap test):** replace the brand name with a competitor's; if the line still holds,
     delete or specify it.

## Boundaries

1. **No fabricated proof.** Never invent a number, benchmark, customer, timeline, or demo scene;
   insert `[need: <fact>]` and ask the owner.
2. **Exact licence naming.** Always name a licence accurately: describe source-available licences
   by what they allow and charge for. Never write "open source" or "açık kaynak" for a licence
   that is not OSI-approved open source. Call a closed product closed when mentioning its source.
3. **No unbacked superlatives or empty claims.** Never publish "best", "world-class", "seamless",
   "next-generation", "en gelişmiş", or "yenilikçi" without a concrete, falsifiable comparison.
4. **No standalone vision.** Never place a vision statement on a screen without a verified fact
   beside it.

## Defaults

1. **Five-second clarity over cleverness.**
   **Rule:** name one market category and one concrete capability in plain words before any brand
   story or secondary product.
   **Not when:** the audience is already inside a deep technical spec written for specialists.
2. **Two-sided honesty.**
   **Rule:** state what is not built or what the product does not do alongside what ships today
   (Eisend 2006).
   **Not when:** a micro-format (button label, 80-character store tagline) has room for one fact
   only.
3. **Plain referents over specialist units.**
   **Rule:** translate engineering jargon into a unit or scene a non-engineer feels, or move the
   specialist term to an engineering page.
   **Not when:** the page targets engineers evaluating that exact standard or API.

## Gotchas

- **Fake intimacy and passion:** "built for your journey" and "passionate team" trigger the
  AI-authorship trust penalty faster than dry facts do. Name founders, dates, and shipped work.
- **Slogan stacks:** three short declaratives ("We build. We simulate. We deliver.") or imperative
  triples fail the swap test and carry zero extractable facts.
- **Keyword-stuffed GEO:** repeating category keywords does not raise AI search citations;
  verifiable statistics, direct links, and crisp definitions do.
- **Metric echo across sections:** repeating the same supplied numbers in Hero, How it works, and
  Status makes a page read like a template. Place each metric once in its strongest section and
  mark missing section-specific facts with `[need: ...]`.

Rationale, evidence, and full examples: `references/guide.md`.
