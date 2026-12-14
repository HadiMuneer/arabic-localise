# Arabic style standard ("Carbon level")

The bar: a native Arabic player should feel the text was *written* in Arabic. The
first in-game test of the NMS mod was rejected for "using English sentence
structure with Arabic words and punctuation". Everything below exists to avoid that.

## The reference example

English (NMS, Carbon description):
> The building block of all organic life. Of critical importance to space travellers,
> as Carbon is used to <FUEL>recharge mining equipment<>.
> The <TECHNOLOGY>Mining Laser<> will harvest Carbon from trees, plants, and all other forms of vegetable.

✗ Calque: `اللبنة الأساسية لكل الحياة العضوية. ذو أهمية بالغة للمسافرين في الفضاء، إذ يُستخدم الكربون لـ...`
✓ Carbon level:
> الكربون هو اللبنة الأساسية لكل أشكال الحياة العضوية، ولا غنى عنه لمسافري الفضاء، فهو يُستخدم في <FUEL>شحن معدات التعدين<>.
> يمكنك جمعه من الأشجار والنباتات وسائر أنواع النبات باستخدام <TECHNOLOGY>ليزر التعدين<>.

What changed: a subject was supplied (English fragments → full Arabic sentence),
"of critical importance" became the idiom لا غنى عنه, the clauses are joined with
و / فـ instead of full stops, the tool sentence was turned around to address
the player (يمكنك جمعه … باستخدام).

## Rules of thumb

- **Known Arabic expression first.** Before building an Arabic sentence, ask
  whether Arabic already says this idea with a known phrase: a proverb, maxim,
  idiom or fixed expression (مثل، قاعدة، تعبير مأثور). If one fits the context,
  use it instead of a translation. It reads as native at once.
  - Example: "Not known to be true ≠ false; it may be unknown" (open-world
    assumption) → عدم الدليل لا يعني دليل العدم.
  - Use it only when all of these hold:
    - The meaning matches exactly, not just roughly.
    - The register fits the audience: a classical maxim suits a lesson or lore
      text, but may jar on a casual UI button.
    - It adds no unwanted connotation (religious, political, regional).
  - If an expression needs explaining, add the plain meaning after it, joined
    with ؛ or فـ.
  - When unsure, fall back to the plain restructured translation.
  - Record each adopted expression in GLOSSARY.md so it stays consistent.
- **Restructure freely.** Merge or split sentences, reorder clauses, drop English
  filler ("simply", "in order to"). Translate meaning, not words.
- **Connectors over full stops.** و، فـ، إذ، أما … فـ، بل، ثم — chains of short English
  sentences read like a telegram in Arabic.
- **Verb-first** where natural (يستجيب الحراس … rather than الحراس يستجيبون …).
- **Address the player as أنت** (masc. singular is the convention unless the
  project uses gender-neutral forms); **imperative** for instructions (اجمع، اضغط، حدّد).
- **UI descriptions use direct verbs**: "Adjusts the brightness" → يتحكم في السطوع,
  not يقوم بضبط السطوع. Avoid يقوم بـ + verbal noun.
- **Drop the English demonstrative**: "This makeshift rifle..." → بندقية مرتجلة… (not هذه البندقية المرتجلة…).
- **One Arabic term per English term**: when two source words differ (makeshift ≠ home-made), keep two Arabic terms (مرتجل ≠ يدوي الصنع) and record both.
- **Avoid تم + verbal noun** ("تم حفظ اللعبة"): use the passive or active verb (حُفظت اللعبة).
- **Settings values shared by many options** (Low/Normal/High) get one fixed form, which is masculine
  (the implied المستوى). Agreeing with each label is impossible when one string serves them all.
- **Technical settings use the platform's established Arabic term** (as in Windows, GPU
  drivers or console UIs): المزامنة العمودية، الدقة، ترشيح الإكساء. Don't coin a new one.
- **Lists of keys or items** are joined with و ("<forward> و<back>"), not English commas.
- **Dialogue choices are verbs** (أعطه بعض الذخيرة / لا تعطه شيئًا); only menu and button hints are nouns.
- **Buttons/labels**: short imperative (احفظ) or noun (الحفظ). Pick one per menu and keep it.
- **Progress strings**: "Scanning..." → جارٍ المسح...
- **Stats with counts** ("%NUM% planets visited"): Arabic number agreement changes
  with 1/2/3-10/11+, so put the label first: `الكواكب التي زرتها: %NUM%`.
- **Punctuation**: Arabic comma ، semicolon ؛ question mark ؟. Keep the digit style
  the game/app already shows (usually Western 0-9).
- **No ligature code points** (ﷲ ﷺ ﷻ U+FDF2…): game charsets lack them and they show as "?". Spell the word out.
- **No harakat** in engines without mark positioning; add only a shadda/hamza when
  it prevents a real misreading and the engine supports it. Tanween on common
  adverbs (شكرًا، قريبًا) is fine where marks render.
- **Arabic has no letter case**: "SCAN" and "Scan" get the same translation.
- **Nicknames vs proper names**: when a name *means* something in the source (weapon nicknames
  like Bastard, Clapper, Lolife), translate the meaning (الوغد، الطقّاقة، الصعلوك) so the Arabic
  player gets the same flavour. Read the item's description first, since names often pun on it.
  Transliterate only true proper names and brands (Saiga, Ashot, VSV).
- **Proper names**: transliterate consistently (Korvax → الكورفاكس) and record gender
  in the glossary; brand/product names may stay in Latin script.
- **Voice and register**: keep characters' voices. Broken speech stays broken
  ("نادا لا تمزح"), war-like races get terse verbs, robots get flat statements,
  first-person narration stays first-person (أستنشق بعمق ثم أطعن نفسي…).
- **Don't soften crude humour or swearing** (it happened twice in Metro). Innuendo and crude jokes keep their body words, and swearing keeps its strength.
- **Don't soften mild swearing.** "Damn" / "Hell" in a narrator's voice stay (تبًّا، اللعنة). Dropping them flattens the character, and it is an easy habit to slip into.
- **Foreign flavour words in subtitles** (Russian "Tikho", "Anu-ka" kept in the English): translate them. An unknown word plus a gloss slows reading. Keep only names and true terms.
- **Never add religious formulas** (على بركة الله، إن شاء الله، الحمد لله) that the source lacks. Translate "All righty then" as حسنًا إذن. Keep them only where the source invokes God.
- **Invented/alien words**: transliterate or keep as the source does; never "fix" them.

## Grammar with placeholders and generated text

Templates like `%ADJ% %NOUN%` are the hardest part. Every fragment must agree with
every other fragment it can be combined with.

- **Reorder**: Arabic adjectives follow the noun. Change the *format string*
  (`%NOUN% %ADJECTIVE%`) and translate fragments to match, if the format is
  itself a translatable string. If it is hard-coded, write fragments that work in
  English order (e.g. adjectives as idafa nouns: "بومة السرعة").
- **Pick one gender/number per fragment family** and record it in the glossary:
  non-human plurals take feminine singular adjectives (النباتات النادرة), so a
  fragment family describing plural things is fem-sing; masculine if every noun
  in the family is masculine. Fix outliers per key and keep that list in a file
  so a regeneration doesn't undo it.
- **Definiteness**: decide whether a fragment is definite (ال) or not based on where
  it is inserted; `%PLANET%` names don't take ال.
- **Case**: fragments inserted as objects may need the accusative (indefinite ـًا);
  prefer phrasings that avoid it.
- **Prepositions glued to placeholders**: `بـ%ITEM%`, `لـ%NAME%` (with tatweel) read
  correctly whatever the inserted word is.
- **Runtime counts with a mass noun**: `<N> من الذخيرة` / `<N> من المال` reads right
  for every N; `<N> طلقة` is wrong for 3-10. Prefer the partitive or label-first form.
- **استبدل X بـY is read both ways** (take X or give X). For replace prompts write
  `X بدلًا من Y` or `X مكان Y`.
- **Runtime-concatenated fragments** ("Buy" + item + "for" + n + "ammo?") break in
  RTL, and in visual order they come out reversed. Translate the full-template keys as whole sentences, and
  flag fragment keys to check in game.
- When grammar can't be made to work for all combinations, prefer a *label: value*
  layout over a sentence.

## Narration and quotations
- Numbers in voiced lines are written as words (أربعون ألفًا), not digits.
- Keep a quotation's rhetorical shape (mirroring, parallelism): «إن لم ننهِ الحروب، أنهتنا الحروب».
- Aphorisms read best in maxim form (من خاض … هزم).
- "Only a few do X" → the exceptive لم/لا … إلا/سوى is livelier than حكر على.
- Never turn a neutral question (هل) into a leading negative one (ألم), because it changes the meaning.

## Context for terse labels

A bare "GAME", "BASE" or "LIGHT" can't be translated from the word alone. Read the key
name and its neighbours (`$ctrl_game` sits among control bindings, so it is a section
header there, not "new game"). If it is still unclear, keep a neutral noun and list it to check in game.
Keep one form per hint family: all button hints are nouns (صناعة وخروج), not a mix
with imperatives.

## Consistency

- Before coining a term, look it up: `loc.py lookup "Mining Laser"` (exact) or
  `--contains`. Reuse what is already there; if two variants exist, choose one,
  fix the others, and add it to GLOSSARY.md.
- Record new terms in GLOSSARY.md **the first time** you translate them, with gender
  and any grammar decision.
- Run `loc.py check` regularly; its "term variants" list is the drift detector.
