# Case study: No Man's Sky Arabic mod (Oct 2026)

A fully worked project. Reuse its code when a new project looks similar. It is at
`~/nms-arabic` (README.md, build_mod.py, translations/GLOSSARY.md).

- **Scale**: 84,332 string ids (~800k English words) across 10 language tables,
  done in ~4 days of overnight sessions. 81,747 translated; 2,585 `DNT_` ids
  (credits, alien glyph lines) intentionally skipped.
- **Pipeline**: `hgpaktool` unpacks HGPAK paks → MBINCompiler (version must match
  the game build) decompiles `*english*.MBIN` to MXML → the regex patches the `English` and
  `USEnglish` columns with `to_visual(arabic)` → recompile → fonts merged with
  Noto Sans Arabic → paragraph styles in `ui/*.MXML` right-aligned → copied to
  `GAMEDATA/MODS/ArabicLocalisation`. One command: `python build_mod.py`.
- **Throughput tricks**, in order of payoff:
  1. *Line maps*: translate each unique English **line** once
     (`work/commmap_*.json`), then compose every key whose lines are all mapped.
     NPC dialogue repeats lines heavily, so this was several times faster than per-key chunks.
  2. *Exact-duplicate autofill*: same English → same Arabic (99_autofill.json).
  3. *Line reuse*: lines that already appear inside translated multi-line strings.
  4. *Generators* for templated families: upgrade-module names, food items,
     ship-part style×part grids, recipe "Requested Operation:" lines, alien word
     dictionaries. Each was a small script mapping English→Arabic by value.
  5. *Uppercase twins*: `FOO` and `Foo`/`FOO_L`/`FOO_U` ids share one translation.
- **Order that worked**: menus/settings → HUD/inventory → items (substances, tech,
  products) → story/missions → NPC dialogue → lore/logs. Rebuild after every
  chunk, and get an in-game screenshot after the first batches.
- **Bugs that cost time**:
  - Re-merging an old chunk file overwrote later hand fixes. `loc.py merge` now
    refuses to overwrite a different existing value without `--force`.
  - Term drift (Gek/Vy'keen spelled two ways, Pulse Drive two ways) needed
    global normalisation passes. Look terms up before coining them.
  - Generated names (missions, items, weapons) needed per-family gender rules plus
    per-key fix lists (`work/itemgen_keyfix.json`, `work/msngen_keyfix.json`)
    that must be re-applied if the family is regenerated.
  - Bash heredocs choked on apostrophes in English text. Write chunk files
    with the Write tool. `cat > file` with no input inside a pipeline hangs.
  - Dialogue typewriter typed reversed lines from the end; mitigated by hoisting
    `<DELAY>` cues (see rendering.md §5). The direction itself can't be fixed.
