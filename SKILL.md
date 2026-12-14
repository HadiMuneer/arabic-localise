---
name: arabic-localise
description: Localise games, mods, apps, websites and other software into natural, native-quality Arabic, end to end. It covers extracting the strings, translating them in batches with a glossary, protecting markup and placeholders, building and installing, and making Arabic render (shaping, right-to-left order, wrapping, fonts) even in engines with no RTL support. Use it whenever the user wants something translated or localised into Arabic (تعريب، ترجمة إلى العربية), wants an Arabic fan translation or Arabic mod for a game, has i18n/locale files (json, po, resx, strings, xml, csv, yaml) to fill with Arabic, asks to continue or resume an Arabic localisation, or reports Arabic showing as boxes, disconnected letters, reversed or left-to-right text. For manga and comics, use the manga-arabic skill instead. Use it even when they just say "translate my game/app to Arabic".
---

# Arabic localisation

The method below took No Man's Sky (84k strings) to a complete Arabic mod. It is
general: the pipeline is *source strings → id→English table → Arabic tables →
write-back/build → in-app check*. The tools live in `scripts/`. The style bar is in
`references/style.md`; read it before translating anything, every session.

## 0. Resume or start?

- A `loc.json` in the project root means work is in progress. Run
  `python <skill>/scripts/loc.py status`, read the project's GLOSSARY.md and any
  progress notes or memory, then go straight to the batch loop (§3). In an
  unattended or scheduled run, don't ask questions. Pick up the next chunk; if
  nothing is left, say so in one line and stop.
- Otherwise start a new project (§1). Small one-off jobs (a single locale file,
  a few hundred strings, a web page) can skip the machinery. Still follow the
  style guide and §2 rendering, protect markup, and validate the output file parses.

## 1. Set up a new project

1. **Find the strings.** Locate the locale/string files, archive format and any
   unpack/decompile tools (for game mods, look for community tools, and match their
   version to the game build). Read a real sample to learn the markup: colour tags,
   icon tags, `%VAR%`/`{0}`/`%s` placeholders, newline form (real `\n`, literal
   `\\n`, `<br>`, `<NEWLINE>`).
2. **Flatten** everything into one `work/english.json` = `{id: English}` with a
   small extractor script that you keep in the project, so it can be re-run after updates.
3. `python <skill>/scripts/loc.py init work/english.json`, then edit `loc.json`:
   set `markup` to a regex matching that project's tokens (the default covers
   common forms) and `skip_prefixes` for ids that must stay untouched (credits,
   debug, invented-language text).
4. Copy `assets/GLOSSARY_TEMPLATE.md` to `translations/GLOSSARY.md`, and seed it
   with the 30-60 core terms (currencies, main tools, factions, menu nouns)
   before batch 1.
5. **Decide the rendering path now.** Follow `references/rendering.md`: put the
   test string in, look at a screenshot, choose native RTL (A) or visual
   pre-shaping (B). This decides the build step and must be settled before scale.
6. Write the **build script** (`build.py`/`build_mod.py`): load all
   `translations/*.json`, write Arabic back into the original format (for path B,
   through `arabic_visual.to_visual` with wrapping), patch fonts if needed, and
   install. Keep originals cached; never edit them in place.
7. Write a short README in the project: how to build, the style rules, and the layout decisions.
8. Translate a **pilot batch** (menus + one long description + one dialogue),
   build, and get the user to look at it in the app. Their reaction to the first
   screenshot sets the quality bar. Expect it to be about phrasing (see
   style.md) and about layout (wrap width, alignment).

If an Arabic translation of the same product already exists (another fan mod, an
official release), follow `references/compare-with-reference.md`: keep your own
translation as the base, compare line by line, turn each loss into a rule, and mine
the reference's *layout* (wrap widths, alignment tricks, font setup) as measurements.

**Scope before you translate.** String tables are often shared with sequels, DLC, consoles and
dead online services (Metro 2033's table carried all of Last Light). Search the game's own
data (configs, level scripts, the executable) for each key name to find which strings the
product really uses, then drop console-only, multiplayer, achievement and dead-service keys.
On Metro this cut the work from about 140k to about 47k words. Keys built at runtime (hint_%d)
won't show up in a byte search, so keep their families.

Priority order that worked: main menu/settings → HUD and core UI → item names
and descriptions → tutorials/missions → dialogue → lore/logs → credits (usually skipped).

## 2. Tools (`scripts/loc.py`, run from the project root)

| Command | Use |
|---|---|
| `status` | counts per table, what's left, by id prefix |
| `todo N [--prefix P]` | next N untranslated `id\|English` (for short labels) |
| `lines N [--prefix P]` | unique unmapped lines of the next N keys → `work/next.txt`; auto-reuses lines translated before |
| `compose OUT.json` | builds `{id: ar}` for every key whose lines are all in `work/linemap_*.json` |
| `merge TABLE FILE...` | merges into `translations/TABLE.json`, checks markup, won't clobber existing different values without `--force` |
| `autofill` | identical English → identical Arabic (`99_autofill.json`) |
| `lookup TERM [--contains]` | how a term was already translated, to check before you coin one |
| `check` | markup/stale/Latin-leftover/harakat problems + term-variant drift |
| `glyphs FONT...` | characters (incl. shaped forms) missing from a font; must be 0 |

`scripts/hbrender.py` draws each pre-shaped glyph through HarfBuzz + FreeType (dots and marks
intact) for building bitmap-font atlases; `scripts/pres_cmap.py IN.ttf OUT.ttf` gives a font cmap entries for every Arabic
presentation form from its own GSUB, so tools without a shaping engine (PIL without
raqm, bitmap-atlas generators) can draw pre-shaped text.
`scripts/arabic_visual.py` handles shaping, reversal and wrapping for LTR-only
engines (path B). `scripts/merge_font.py` adds Arabic glyphs to a TTF.
Translation tables are `{id: {"en": English at translation time, "ar": Arabic}}`,
which lets `check` spot strings whose English changed after a game update.

## 3. The batch loop

1. `loc.py status`, then choose the next group (by table or `--prefix`).
2. Get the source text:
   - Sentences/dialogue/descriptions: `loc.py lines 300 --prefix X`, then read
     `work/next.txt`.
   - Short labels and names: `loc.py todo 200 --prefix X`.
3. Look up any names and terms you're unsure of (`loc.py lookup`, GLOSSARY.md).
4. Translate and **write the file with the Write tool** (shell heredocs break on
   apostrophes):
   - lines → `work/linemap_NNN.json` `{English line: Arabic line}` (then
     `loc.py compose work/bNNN.json`)
   - keys → `work/bNNN.json` `{id: Arabic}`.
   Keep every markup token exactly as it is. Mirror the line count of multi-line
   strings. For big repetitive families (names built from parts, tiered upgrades,
   recipes), write a small generator script instead of translating by hand. Record
   its grammar rule in the glossary, and keep per-key fixes in a file that is
   re-applied after any regeneration.
5. `loc.py merge <table> work/bNNN.json` must show 0 problems, so fix and re-merge.
   Then run `loc.py autofill`.
6. Build, then run `loc.py glyphs <fonts>` (0 missing).
7. Every few batches, run `loc.py check` and fix drift in the tables directly.
   If a chunk file is ever re-merged, it won't silently undo those fixes.
8. **Checkpoint**: add new terms and grammar decisions to GLOSSARY.md under a
   dated batch heading. Update the progress note or memory with counts, the next
   group and the exact next command, so a fresh session can resume cold.

Chunk size: roughly 300-700 lines or 200 short labels per file, sized so you can
translate it carefully at Carbon level. Quality matters more than speed. Don't
switch to a literal style to go faster.

## 4. Quality bar

Read `references/style.md`. In short: write it the way an Arabic game would say it.
First check whether a known Arabic phrase, proverb or idiom already carries the
meaning, and use it when it fits the context. Otherwise restructure sentences, use connectors (و، فـ، إذ، أما…فـ), address the player as أنت,
use imperatives for instructions, keep characters' voices, and make generated
text agree in gender and number. Before merging, re-read a few strings as
an Arabic reader would. If any sounds translated, rewrite it.

## 5. After it's "done"

- Check the whole build in the app with the user: long paragraphs, wrapped
  colour spans, placeholders, dialogue, generated names. Calibrate wrap widths from
  screenshots (rendering.md §3).
- After a game or app update, re-run the extractor and `loc.py status` and `check`.
  Stale entries show where the English changed.
- When nothing is left, tell the user plainly. Offer to delete any recurring job
  that was set up for the work (don't delete it without asking).

## References

- Manga and comics: use the separate `manga-arabic` skill.
- `references/style.md`: phrasing standard, worked example, placeholder grammar.
  **Read every session.**
- `references/rendering.md`: native-RTL vs LTR-only engines, wrapping,
  alignment, typewriter text, fonts, verification.
- `references/case-study-nms.md`: the full No Man's Sky project. What worked,
  what cost time, and where its code lives.
- `references/case-study-metro.md`: Metro 2033 Redux (4A Engine): bitmap-font atlas,
  per-file charset, repacking archives, compared against an existing Arabic mod.
- `references/compare-with-reference.md`: using an existing Arabic translation.
