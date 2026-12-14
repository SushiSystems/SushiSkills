# Cross-language audit checklist

Run this pass during Step 4 of `SKILL.md`, ordered by the three slop axes from Shaib et al. (2025):
information utility, information quality, and style quality. Each language file beside `SKILL.md`
holds the full repair rules for its register.

## 1. Information utility (density and relevance)

- Does every paragraph carry at least one concrete fact, decision, or constraint? Delete pure
  setup, signposting ("In this section we examine..."), and restating summaries.
- Read only the first sentence of each paragraph. Does the argument hold? Cut sentences that assert
  nothing disputable.
- Check for **false ranges** (`from X to Y`, `X'ten Y'ye kadar`) where X and Y do not form a real
  scale. Replace with the exact set.
- Check for **importance inflation** ("pivotal", "enduring legacy", "tarihi öneme sahip") attached
  to ordinary events. State the measurable consequence instead.

## 2. Information quality (factuality and calibration)

- Are verified claims stated directly, without diffuse hedging (`may`, `might`, `olabilir`)?
- Are unverified points named once with what would verify them?
- Check for **vague attribution** ("experts argue", "studies show", "uzmanlar belirtiyor"). Name
  the source or drop the claim.

## 3. Style quality (structural and lexical patterns)

| Pattern | English signal | Türkçe signal | Positive repair |
| --- | --- | --- | --- |
| Opener filler | Restating the prompt; "Great question" | "Elbette", "İşte...", "Bu yazıda..." | Lead with the answer |
| Additive paragraph opener | Consecutive paragraphs starting with "X also...", "Another...", or bridge-thesis mini-paragraphs | Consecutive paragraphs starting with "X da/de...", "Başka bir ... de...", "...lerden biri de..." | Open directly with the subject, scene, or causal link |
| Additive connective | Moreover / Furthermore / Additionally | Bu bağlamda / Bununla birlikte / Dahası; or stripped staccato prose lacking natural `edat`/`bağlaç` | Use living causal/pragmatic glue (`so`, `because`; Türkçe `ama, çünkü, oysa, yine de, üstelik, bile, diye, rağmen`) instead of bureaucratic frames or bare periods |
| Corrective contrast | not just X, but Y; it's not X, it's Y | sadece X değil, aynı zamanda Y; >3 "değil" | State Y directly |
| Rule of three | Closed symmetric triple | "hızlı, güvenli ve ölçeklenebilir" | Keep only items backed by facts |
| Copula avoidance | serves as / stands as / represents | işlevi görmektedir / konumundadır / teşkil etmektedir | Use `is` / `are` or `-dır` / `var` |
| Evaluative word | robust, comprehensive, crucial, pivotal | kapsamlı, kritik, kilit, sorunsuz, güçlü | Replace with a number, mechanism, or name |
| Unquantified intensifier | significantly, substantially, dramatically | oldukça, son derece, büyük ölçüde | Give the delta or delete |
| Hidden verb | perform a validation, conduct an analysis | ölçüm gerçekleştirmek, senkronizasyon sağlamak | Use the finite verb (`validate`, `ölçmek`) |
| Agentless passive | is validated by the renderer | renderer tarafından doğrulanmaktadır | Make the actor the subject |
| Uniform verb ending | (n/a) | Every sentence in `-mektedir`/`-maktadır`, or stacked `-r`/`-ir`/`-ar` (geniş zaman) monotony | Harmonize `-yor` (current/living action) and `-r` (rule/invariant), plus `-di` and nominal predicates |
| Inverted sentence | (n/a) | Predicate not final; object/adverbial after verb | Move focus before the final predicate |
| Empty preposition frame | in terms of, with regard to | kapsamında / çerçevesinde / noktasında / -e yönelik | Cut the frame and link nouns directly |
| Participial opinion tail | ..., highlighting / underscoring / ensuring | ...na katkıda bulunarak, ...ni gözler önüne sererek | Cut the tail or write a concrete second sentence |
| Em dash / bold overkill | >1 em dash per ~300 words; bold-lead-in bullets | Any em dash outside dialogue; bolded filler phrases | Use comma, period, colon, or plain prose |
| Closing template | In conclusion; Overall; Let me know if... | Sonuç olarak; Özetle; Umarım faydalı olmuştur | Delete and stop on the last fact |
| Flat rhythm | Every sentence 15–25 words, identical openers | Equal-length sentences with identical cadence | Mix short declaratives with longer complex lines |
