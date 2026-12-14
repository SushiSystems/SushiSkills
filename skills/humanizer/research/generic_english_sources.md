# English sources

Literature review originally run 2026-08-28; renewed 2026-12-14 for AI agents and frontier models.
The rules in `../SKILL.md`, `../references/checklist.md`, `../references/register.md`, and
`../generic_english.md` cite these.

## Style authorities
1. Strunk, *The Elements of Style* — gutenberg.org/files/37134/37134-h/37134-h.htm
2. Orwell, "Politics and the English Language" — orwellfoundation.com
3. Williams & Bizup, *Style: Lessons in Clarity and Grace* (characters as subjects, actions as verbs, old-before-new, stress position)
4. Pinker, *The Sense of Style* — the curse of knowledge; classic style
5. Zinsser, *On Writing Well* — clutter, qualifiers, adjectives
6. GOV.UK A–Z style guide — guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/style-guides/a-to-z-style-guide/
7. Microsoft Writing Style Guide, top 10 — learn.microsoft.com/en-us/style-guide/top-10-tips-style-voice
8. Google developer documentation style guide, voice and tone — developers.google.com/style/tone
9. digital.gov plain language guides — digital.gov/guides/plain-language

## Corpus, stylometry, and AI "slop" research
10. Kobak, González-Márquez, Horvát & Lause, "Delving into ChatGPT usage in academic writing through excess vocabulary" — arxiv.org/abs/2406.07016. 14M PubMed abstracts; 2024 excess vocabulary is style words (66% verbs, 18% adjectives). delves r=25.2, showcasing r=9.2, underscores r=9.1; potential δ=0.041, findings δ=0.027, crucial δ=0.026.
11. Liang et al., "Monitoring AI-Modified Content at Scale" (ICML 2024) — proceedings.mlr.press/v235/liang24b.html. 6.5–16.9% of reviews at ICLR/NeurIPS/CoRL/EMNLP LLM-modified; correlated with lower reviewer confidence.
12. Juzek & Ward, "Why Does ChatGPT 'Delve' So Much?" (COLING 2025) — aclanthology.org/2025.coling-main.426/. RLHF is the likely driver; raters prefer the overused words.
13. Juzek & Ward, "Word Overuse and Alignment in LLMs" — arxiv.org/abs/2508.01930
14. Wikipedia:Signs of AI writing (WikiProject AI Cleanup, WP:AISIGNS) — en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing. Era-versioned word lists plus structural tells: negative parallelisms, rule of three, importance inflation, false ranges, compulsive summaries, vague attribution, excessive boldface, ~10% drop in is/are.
15. Shaib, Chakrabarty, Garcia-Olano & Wallace (2025), "Measuring AI 'Slop' in Text" — arxiv.org/abs/2509.19163. Empirical taxonomy of AI slop across three axes: Information Utility (density, relevance), Information Quality (factuality, bias), and Style Quality (templates, repetition, hollow transitions); human slop judgments correlate most strongly with low information density.
16. Paech, Roush, Goldfeder & Shwartz-Ziv (2025 / ICLR), "Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models" — arxiv.org/abs/2510.15061. Certain slop patterns occur >1,000x more frequently in LLM outputs than in pre-ChatGPT human text; naive token banning breaks down, whereas targeted phrase/pattern suppression works.
17. Chakrabarty, Laban & Wu (2025), "AI-Slop to AI-Polish? Aligning Language Models through Edit-Based Writing Rewards and Test-time Computation" — arxiv.org. Edit-based taxonomies and test-time critique/revision turn generic LLM drafts into prose preferred by experienced human writers.
18. Roongta, Gaddipati & Huynh (2026), "SlopBench: How Well Can We Rank Language Models by Slop? A Multi-Domain Benchmark of Repetitive AI Writing" — arxiv.org/abs/2609.33905. Ranks models on opener repetition, paragraph rhythm, word-band adherence, and fixed lexical constructions across emails, essays, social posts, and workplace chat.
19. Sourati et al. (2025), stylometric homogenization and loss of authorial identity in LLM-assisted prose; RLHF acts as a stylistic sink reducing collective diversity unless grounded in rich contextual seeds.
20. "Beyond Checkmate: exploring creative chokepoints in AI text" — arxiv.org/pdf/2501.19301 (burstiness, perplexity).
21. "Stylometry can reveal artificial intelligence authorship" — ncbi.nlm.nih.gov/pmc/articles/PMC12558491/.

## Prompting, negative constraints, and agent-skill design
22. Castricato et al. (2024), "Suppressing Pink Elephants with Direct Principle Feedback" — arxiv.org. Prompting LLMs to avoid named tokens activates them in representation space; positive framing and critique-revision outperform raw ban lists.
23. "Do not think about pink elephant! Analyzing the White Bear Phenomenon in Large Models" (2024/2025) — arxiv.org. Extends ironic-process failure to LLMs under negative constraints.
24. Madaan et al. (2023), "Self-Refine: Iterative Refinement with Self-Feedback" — arxiv.org. Generate → Critique → Revise loop improves prose quality over single-pass generation.
25. Agent Skills open specification & Anthropic engineering guidance (2025–2026) — agentskills.io, anthropic.com. Three-tier progressive disclosure (frontmatter metadata, lean SKILL.md body, on-demand references), third-person trigger descriptions, and explicit gotchas sections.

## Technical writing houses
26. Beams, "How to Write a Git Commit Message" — cbea.ms/git-commit/
27. Linux kernel, "Submitting patches" — kernel.org/doc/html/latest/process/submitting-patches.html
28. Go Doc Comments — go.dev/doc/comment
29. Rust API Guidelines, Documentation — rust-lang.github.io/api-guidelines/documentation.html
30. Henderson, Architecture Decision Record collection — github.com/joelparkerhenderson/architecture-decision-record

## Punctuation
31. Washington Post, "Some people think AI writing has a tell — the em dash" (2025-04-09)
32. Rolling Stone, "ChatGPT Hyphen"
33. slopdetector.org/blog/em-dash-ai-tell-data — human 1–3 per 1k words, ChatGPT 8–15, Claude 3.5 Sonnet 6–12
34. oliviacal.com/post/ai-writing-tells
35. library.etbi.ie/sources2/aisigns
