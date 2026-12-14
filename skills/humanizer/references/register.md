# Humanizer: register and rationale

Read this when choosing a register or when a draft still reads flat after the checklist pass. The
workflow, boundaries, and defaults live in `../SKILL.md`.

## Why generated prose triggers skepticism

LLM post-training (RLHF) rewards safe, polite, high-probability continuations, turning models into
a stylistic sink (Juzek & Ward 2025; Sourati et al. 2025). Readers spot generated prose less from
any single word than from low information density, predictable syntactic templates, and flat
sentence rhythm (Shaib et al. 2025; Roongta et al. 2026). Once a reader detects the template, they
skim past the real facts.

Vocabulary lists age within a year as model families shift. Structural rules hold across models:
grounding every paragraph in concrete facts, naming actors and finite verbs, varying rhythm, and
stopping when the point is made.

## Why positive operators beat raw ban lists

Prompting a model with "do not use X" forces it to activate X in its representation space (the Pink
Elephant / White Bear effect; Castricato et al. 2024). Models respond to pure ban lists by swapping
one cliché for a synonym of equal emptiness. Working from a fact inventory, drafting with positive
structural operators, and running a targeted edit pass (Madaan et al. 2023; Chakrabarty et al.
2025) produces sharper prose with fewer regressions.

## Language files

Each file sits beside `SKILL.md` (not under `references/`). They are built from each language's
own corpus evidence and style authorities, not translated from one another.

| File | Language | Register |
| --- | --- | --- |
| `generic_english.md` | English | Default: documentation, commits, PRs, design notes, chat replies |
| `plain_english.md` | English | CEFR B1–B2, international readers, plain and natural |
| `hood_english.md` | English | Informal street and internet English |
| `generic_turkish.md` | Türkçe | Varsayılan: belge, commit, PR, tasarım notu, sohbet yanıtı |
| `hood_turkish.md` | Türkçe | Sokak, argo ve internet Türkçesi |

Every file ends with before/after pairs. Corpus evidence and full citations live in `research/`,
one sources file per register.

## Register calibration

A commit message is terser than a design note; a chat reply is looser than a PR description; a guide
addresses *you*, while an architecture chapter describes what *the renderer* does. The structural
boundaries apply across all of them. Generic registers stay plain and direct without forced
warmth, banter, or slang. The hood registers exist only for tasks that explicitly call for informal
speech.
