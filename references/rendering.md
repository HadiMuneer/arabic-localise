# Getting Arabic on screen

Two cases. Find out which one you are in **before** translating at scale. Put one
test string in the target and look at a screenshot:

    test: "مرحبا بالعالم 123 (Test)"

| What you see | Meaning | Path |
|---|---|---|
| Connected letters, right-to-left, "123 (Test)" readable | engine has shaping + bidi | **A: native** |
| Boxes / blanks | font lacks Arabic glyphs | add glyphs (below), re-test |
| Separate letters, reversed order (ا ب ل ع ا ل…) | LTR-only, no shaping | **B: visual pre-shaping** |
| Connected but in reverse order | shaping but no bidi | B, but skip reshaping (reverse only) |

## A: Native RTL (web, Android/iOS, Godot 4, modern Unreal, Qt...)

- Store plain logical-order Arabic. Do **not** reshape or reverse; that breaks it.
- Set direction: `dir="rtl"` + `lang="ar"` (HTML), `android:supportsRtl`, Godot
  `text_direction`, etc. Mirror layouts (icons, progress bars, back arrows) where
  the platform expects it.
- Pick a font with Arabic coverage (Noto Sans/Naskh Arabic, Cairo, Tajawal, IBM Plex
  Sans Arabic; all OFL).
- Unity uGUI and TextMeshPro do not shape Arabic out of the box. Use an RTL plugin
  (e.g. RTLTMPro) or treat it as path B.

## B: LTR-only engine (proven on No Man's Sky)

The engine draws code points left to right and can't join letters, so the
build does the text-engine work and writes the result into the game's string files.
Translators always write normal logical-order Arabic; the build step converts it.

1. **Shape**: `arabic_reshaper` maps letters to contextual presentation forms
   (U+FB50-FEFF), including lam-alef ligatures. Strip harakat (the engine can't position them).
2. **Reverse each line**, but keep LTR runs intact: Latin words, digits, `%VAR%`
   placeholders, icon tags. Mirror brackets `()[]{}«»`. Re-pair colour spans so
   the opening tag comes before the span's leftmost glyph.
3. **Wrap yourself.** If the engine wraps a reversed string it breaks from the
   logical *end*, so lines stack bottom-to-top. Wrap in logical order with real
   glyph advance widths, then reverse each line. Too wide → the engine re-wraps and
   scrambles order; too narrow → just shorter lines. Default to the narrowest
   panel measured and widen per id pattern (e.g. `_DESC$` → 26em).
   *Measure a panel*: in a screenshot of a re-wrapped paragraph, the first line
   fit and the next word didn't; `Metrics.width()` of both bounds the capacity.
   Colour spans crossing a break are closed and re-opened on the next line.
4. **Right-align paragraphs** in UI layout files if the engine exposes alignment.
   Only flip *multi-line paragraph* styles. Flipping every label broke the NMS
   inventory grid, and text boxes wider than their visible panel got clipped
   when right-aligned (keep an exclude list).
5. **Typewriter text**: dialogue/console text revealed char-by-char types in
   stored order, so a reversed line types from its end. You can't fix the
   direction from strings. Move pause cues (`<DELAY>`, `<AUDIO>`) to the start of each
   visual line so a half-typed line never freezes on screen, and keep stuttered
   fragments ("- kzzkt -") unbroken across wraps.
6. **Fonts**: merge Arabic glyphs into each game font with
   `scripts/merge_font.py` (base block + both presentation-form blocks, scaled
   ~1.1x so Arabic doesn't look tiny). Ship the Noto OFL licence.
7. **Verify**: `loc.py glyphs <patched fonts>` must report 0 missing (it checks the
   shaped forms too). Then take an in-game screenshot of: a long paragraph, a
   coloured span that wraps, a string with `%VAR%` and digits, a button, a
   dialogue line. The engine is the only real test.

`scripts/arabic_visual.py` implements steps 1-3 and 5. Adapt its `_TOKEN` regex
to the project's markup (it ships with NMS tags: `<IMG>X<>`, `<TAG>..<>`,
`%VAR%`, printf `%i`, `<NEWLINE>`, `<DELAY>/<AUDIO>`). Pure-LTR lines (codes,
Latin names) pass through untouched.

## Bitmap-font engines (proven on Metro 2033 Redux)

- If strings are stored as indices into a per-file charset, the character budget
  covers Latin and every presentation form you use. **Find the real byte limit from the
  original file's highest byte and any working mod's**: Metro breaks at 0xE0+, not 0xFF. Count distinct characters at build time
  and fail loudly when over.
- Glyph tables may be indexed by that byte code, not by Unicode. Then every font's
  table must be regenerated from the final charset on each build.
- One shared atlas is easiest. Point every text font at it (texture index and 1/size
  fields) and render 1-2 glyph sizes matched to the original cap heights.
- **Identify the atlas texture format from the original, never from a mod.** Decode
  it as each candidate (BC1, BC4, BC3...) and look at every channel. A wrong guess can
  still decode to something legible. Copy the channel meaning too (Metro: R fill,
  G outline) and leave padding for the outline.
- **Draw atlas glyphs with `scripts/hbrender.py`** (HarfBuzz + FreeType). It shapes each
  presentation form from its base letter in context (ZWJ), so fonts that add dots and marks
  as separate glyphs (Noto, most modern fonts) keep them. PIL without raqm drops them
  ("مں"). `scripts/pres_cmap.py` is only a fallback for simple fonts.
- **Match the game's visual identity.** Decode the original font atlases and look at
  them (condensed sans? hand-lettered?). Offer the user 3-5 OFL candidates rendered on
  real screenshot backgrounds. Treat a distress/worn effect as a style option for menus
  only, and keep long text clean.
- **Keep the game's own Latin glyphs.** Copy the original Latin, digit and punctuation
  bitmaps into the new atlas with their metrics, shifted to each font's baseline. Watch for
  negative rect coordinates (stored as 65535).
- **Contrast:** if the atlas has an outline/halo channel, build it from the undistressed
  glyph and make it solid (about 3px). The engine colours it, so one atlas reads on both
  dark and light backgrounds. Simulate on crops of real screenshots in both cases.
- **No alignment control?** Fake right alignment by left-padding each visual line with
  spaces up to the box width. Only do this for panel text; subtitles are usually centred.
- **arabic_reshaper's default ligatures** turn الله into the single code point ﷲ (plus about 280 other ligatures). Game fonts and charsets lack it (it showed as "?" in the reference mod). Enable only the `ARABIC LIGATURE LAM WITH ALEF*` entries in its config.
- **Every new symbol costs a charset slot** (♪, …, „): fold typography to ASCII, and put song lyrics in «».
- Bidi check: a line ending in a Latin word plus punctuation (`بـSteam.`) must put the
  full stop on the far left. Hand-rolled reversers get this wrong.

## Pre-rendered videos (cutscenes without in-game subtitles)

- If the game never shows subtitles on a video (even in English), burn them into the
  video. Re-encode with the original codec and container (Theora .ogv for 4A games).
- **Don't rely on libass with decorative or colour (COLR) fonts.** It drew Blaka Ink's lam-alef,
  and many of plain Blaka's letters, as boxes. Shape each line with HarfBuzz
  (`hbrender.shape_line`), save transparent PNGs with a solid outline, and use ffmpeg
  `overlay=...:enable='between(t,a,b)'` per cue. That way videos and game text use one rendering path.
- Check a frame at a line containing لا / الأ before encoding everything.

## Repacking archives

- Match the original storage exactly, including compression. Engines may accept the index
  but crash on stored data.
- When a record grows, every enclosing size field must grow too (record, font, chunk,
  file). Diff a known-working mod's headers against the original to find them all.
- Add a new package instead of rewriting the big ones, keep the original index cached,
  and self-check the build by reading every new file back through your own reader.
- Crash triage on Windows: Application log, event 1000 (faulting module and offset).

## Which slot to override

Modding a game that has no Arabic option: overwrite the **English** column/file
(and US English if separate) and tell users to keep the game on English. Adding a
new language slot usually needs code changes. Keep the original files cached
so a game update can be rebuilt from scratch (stamp the extraction with the pak
mtimes).

## Don'ts learnt the hard way

- Don't patch binary globals or config files whose decompiler field names don't
  match the game version; values were mislabelled in NMS and the file didn't round-trip.
- Don't trust `\n` handling: some files store literal `\n`, others real newlines,
  others `<NEWLINE>`. Check the raw source first.
- Bidi control characters (LRM/RLM/isolates) render as boxes in LTR engines, so strip them.

## Subtitle timing: measure it, don't trust it
Cue times in a string table that the original language never displays (Metro 2033's
`<time=ms>` video tags) were never checked against the audio and drifted by up to 3 s.
Take the times from the speech instead: `scripts/align_video_subs.py` transcribes the
soundtrack with faster-whisper word timestamps and aligns each English cue's words to
the spoken words with difflib. Pitfalls found:
- Whisper invents text over music ("This is a work of fiction..."). Use `vad_filter=True,
  condition_on_previous_text=False`.
- A stray one-word match far away stretches a cue. Keep only the largest run of matched
  words with gaps under 2 s.
- Split cue words on dashes too ("future--our"), or the line's start never matches.
- Give each cue at least ~0.33 s per word (min 1.2 s), growing backwards, never overlapping.
- Compare the transcript with the cue text: the voice may say lines the text lacks
  (Metro's good ending: "They are among us now."). Add them to the translation.
