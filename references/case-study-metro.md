# Case study: Metro 2033 Redux (4A Engine), Nov 2026

Project: `~/metro2033-arabic` (build.py, tools/, translations/GLOSSARY.md).
Compared against the Shyizer Arabic mod (`reference/`).

## Format (reverse-engineered, tools/vfx.py, tools/lng.py)
- `content.vfx` is the index and `contentNN.vfsN` are the packages. File names are
  XOR'd with a per-entry key byte. Data is LZ4, in blocks of `[u32 size incl. 8-byte
  header][u32 unpacked][raw lz4]`, and each block may reference the previous 64 KiB.
- Mod by **adding a package** (`content28.vfs0`) and repointing entries. Files must be
  stored compressed. Raw stored files crashed the game, even with sizes equal.
- `localization/stable_us.lng` holds chunks 0/1/2. Chunk 1 is a per-file charset (UTF-16).
  Chunk 2 is `key\0` + bytes, where byte b means charset[b-2]. That allows at most about
  250 distinct characters per language file, Latin and Arabic presentation forms together.
- The string table is **shared with Last Light Redux**. Keys `2033\...` are 2033's own
  subtitles, `voices\...` are Last Light's. Do the product's own keys first.
- Fonts are bitmap atlases. A config.bin chunk lists 14 fonts. The 6 text fonts have
  glyph tables **indexed by the lng byte code** (count = charset+2, 23-byte records:
  `0f000000 04` + x,y,w,h,offx,offy,adv,0,0 as u16/i16). Each font header has a
  whole-record size, a texture string index, two 1/texsize floats, a table size and a count.
  Growing a table means updating all of them plus the two chunk-level sizes.
- All six fonts are pointed at the one 1024px atlas (`font_metro_for_map_us`, **BC1**:
  R = glyph fill, G = fill + ~3px outline; `.1024` holds the top mip and `.512` holds
  the 512→1 chain). Two glyph sizes share the atlas,
  and each font keeps its own vertical offset.

## Rendering
- Path B: python-bidi `get_display(arabic_reshaper(..), base_dir='R')`, with `<tags>`
  swapped for private-use characters during bidi.
- Wrap widths per key are measured from the reference mod's `<br>` lines. Right alignment
  is faked with leading spaces, as the reference did for panel text.
- Almarai Bold lacked 34 presentation-form cmap entries → `scripts/pres_cmap.py`.

## Byte limit
- **Bytes 0xE0 and above break in game.** That character swallows the bytes after it, so
  "غاما" showed as "اماCED" and "النصوص" was cut after ص. The budget is 222 characters
  (bytes 0x02-0xDF) for Latin and Arabic presentation forms together. Full Arabic needs about 130,
  so fold rare Latin in untranslated text (accents, Cyrillic homoglyphs, typographic quotes)
  and make the build fail when the budget is exceeded.

## Subtitles and speech
- Subtitle keys are the voice file path under `content/sounds.us/` (`2033oices\l00_intro\miller_18`).
  Video narration lives under the video's name (`2033\intro`), with `<time=ms>` cue tags.
  Translate each timed piece on its own and shape/wrap it separately, keeping the tags in order.
- "No subtitle in the intro" was the Subtitles option plus untranslated text, not missing data.
  Map sound files to keys *before* transcribing anything (faster-whisper large-v3 on GPU
  found only ~80 unkeyed 2033 lines, mostly loading-screen narration and barks).

## Fonts (final)
- Menus: Noto Sans Arabic wdth 62.5 / wght 800 + worn-paint distress. Text: Blaka Ink.
  Latin copied from the game's own menu/regular fonts. Built by `tools/atlas.py` with hbrender.

## Player comfort
- metro.exe installs a low-level keyboard hook that eats the Windows key, and the build has no
  windowed-mode option (only `r_fullscreen` in Steam's userdata user.cfg). `tools/winkeys.ps1`
  installs a newer hook after the game starts (newest hook runs first) and performs Start,
  Win+Shift+S, Win+D, Win+Tab and Win+E itself. It caught the keys, but opening Start on top of
  the exclusive-fullscreen game **froze the game**. v2: lone Win minimises the game first (like
  Alt+Tab) and then opens Start; Win+Shift+S presses F12 and copies the Steam screenshot to the
  clipboard, with no focus change. Earlier, and `r_fullscreen off` was ignored. Don't force
  shell UI over an exclusive-fullscreen game. Use Steam's F12 screenshots (saved under
  `Steam/userdata/<id>/760/remote/<appid>/screenshots`, readable by Claude) and Alt+Tab.

## What cost time
- I changed a font choice the user had agreed (clean menu text instead of worn) without asking.
  The user caught it. When a technical problem conflicts with an agreed choice, adapt the
  choice (lighter wear) and say so. Don't silently swap it.
- Atlas written as BC4 because the reference's file *happened* to decode cleanly as BC4.
  In game every glyph came out as chopped strokes and dots. The original was BC1 with
  an outline channel. My own simulation of the glyph tables looked perfect, because it
  read my source PNG and not the encoded texture.
- Stored files instead of LZ4: access-violation crash. Then a missed per-font size
  and texture-index field: a second crash. Both would have been caught by diffing
  against the working mod's index and headers first (now in compare-with-reference.md).
- Testing: SendKeys does not reach the fullscreen game. Screenshots work
  (`tools/shot.ps1`). Crashes show up in Windows Application log event 1000.

## Result (2026-11-29)
- About 47k player-facing words for Metro 2033 (out of 140k in the shared table), translated in about 28 batches
  in two days. Each batch was compared with the Shyizer mod and logged in work/compare_log.md.
- Recurring wins for ours: Arabic proverbs and idioms where the reference calques, songs translated,
  consistent item names, no bidi or ligature bugs. Recurring wins for theirs: military and technical
  terms, not softening crude lines, simpler subtitles (no transliterated flavour words).
- Reuse: loading-screen texts and the tag-free intro/endings are the same narration as the
  subtitles, so translate once and copy them.
