---
name: humanizer
description: Removes AI prose patterns and tightens human-facing writing in English or Turkish. Use proactively before sending or saving any prose a human will read — documentation, READMEs, design notes, architecture chapters, articles, chat replies, commit messages, PR descriptions, decision comments, emails, and reports. Applies to prose only, never to code, config, logs, or tabular data.
---

# Humanizer

Run this pass before prose reaches a reader. LLM writing fails on three axes (Shaib et al. 2025,
Paech et al. 2025, Chakrabarty et al. 2025): low information density, ungrounded claims, and
repetitive structural templates. Raw ban lists prime forbidden tokens (Castricato et al. 2024), so
ground the draft in concrete facts and positive operators, then run a real edit pass.

## Workflow

1. **Load the register file** beside this `SKILL.md` (not under `references/`):
   `generic_english.md` (default), `generic_turkish.md` (varsayılan), `plain_english.md`,
   `hood_english.md`, or `hood_turkish.md`. Use a non-generic register only when the owner or task
   asks.
2. **Inventory concrete material before drafting.** List the real numbers, file paths, tool names,
   commands, dates, limits, or specific mechanics the piece will name. When writing an essay
   without supplied metrics, ground it in concrete scenes and named mechanisms (`git blame`, a
   year-end cron job, a 400-line handler) rather than abstract metaphors or invented statistics.
3. **Draft with positive operators:**
   - Put a concrete mechanism, observation, or measurement where an evaluative adjective would sit.
   - Make the acting person or component the subject and its concrete action the finite verb.
   - Start each sentence with what the reader already holds and end it on the new fact.
   - Vary both sentence length (mix 5-word sentences with 25-word ones) and paragraph length
     (mix 1–3 sentence paragraphs with 6–8 sentence ones).
   - Stop on the last substantive point.
4. **Run a separate edit pass before outputting.** For any piece over 300 words, do not trust a
   single forward pass — especially on lightweight models, which under-report their own templates
   in the same turn. Re-read the finished draft against `references/checklist.md` and the loaded
   register file, and rewrite every sentence that hits these checks:
   - Contrast templates (`not X, but Y` and variants): keep at most one in the entire piece.
   - Padded three-item lists: keep only items that earn their place with distinct facts.
   - Uniform paragraph blocks: split or merge until paragraph lengths clearly vary.
   - Wrap-up or moralizing final paragraph: delete it and end on the last concrete observation.

## Boundaries

1. **Fact over evaluation.** Never leave an unquantified intensifier or evaluative adjective
   standing in for a measurement, mechanism, or name. Never invent statistics or percentages when
   no source supplied them.
2. **Asymmetric uncertainty.** Always assert what you verified and state what you did not verify
   once, naming what would settle it. Never scatter hedges across verified claims, and never state
   unchecked claims as fact.
3. **No template framing.** Never repeat contrast templates across a document (at most once), and
   never append a restating summary, moralizing closer, or closing offer to a document.

## Defaults

1. **Direct actor-verb sentences.**
   **Rule:** name the actor as subject and its action as a finite verb; keep `is` / `are` or `-dır`
   when a copula states the truth.
   **Not when:** the actor is unknown, irrelevant, or repeating the sentence's established topic.
2. **Structural compression.**
   **Rule:** read only the first sentence of each paragraph and confirm the argument holds; cut
   sentences that assert nothing disputable or restate the previous line.
   **Not when:** a step-by-step procedure requires explicit ordering of short actions.
3. **Proportional polish.**
   **Rule:** match editing depth to the artifact — full edit pass on docs, PRs, articles, and
   reports; light cut on one-line status replies. Keep generic registers plain, concrete, and free
   of forced personality, slang, or grand essay metaphors.
   **Not when:** the owner asks for an informal, literary, or hood register.

## Gotchas

- **Lexical swapping:** replacing one cliché word with a synonym leaves the slop intact. Replace
  the phrase with the underlying mechanism or fact.
- **Template escapes:** adding inverted Turkish sentences (devrik cümle) to break `-mektedir`
  rhyme trades one AI signature for another; vary finite verb endings instead.
- **Listicle drift:** turning a coherent explanation into bold-lead-in bullets lowers information
  density. Write prose unless items are truly parallel.
- **False ranges:** `"ranging from X to Y"` signals generated text even when every word is plain.
  State the exact scope instead.
- **Additive paragraph stacking:** once filler connectives are cut, models often open consecutive
  paragraphs with `"X also..."`, `"Another..."`, or Turkish `"X da/de..."` / `"...lerden biri
  de..."`. Open each paragraph directly with its subject, scene, or causal link instead.
- **Single-pass self-audits on small models:** asking a lightweight model to draft and audit in
  one pass produces missed defects. Use a second turn or a stronger reviewer pass for long prose.

Rationale, register table, and why negative ban lists fail: `references/register.md`.
