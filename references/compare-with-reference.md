# Comparing with an existing Arabic translation

Use this when another Arabic version of the same game or app exists (a fan mod, an
official release). It was first used for Metro 2033 Redux against the Shyizer mod. The
manga version of the method is in the manga-arabic skill and follows the same rules.

## Getting the reference into text

- Unpack it with the same tools you use for the game. Diff its archive index against the
  original to see exactly which files it changed. That diff tells you how they made
  Arabic render (fonts, configs, textures) before you read a single string.
- If it ships visual-order text (shaped presentation forms, reversed, pre-wrapped,
  space-padded), turn it back into logical Arabic for comparison: split on the line-break
  token, strip the padding, reverse each line, put the Latin, digit and tag runs back in
  reading order, mirror brackets, then apply NFKC to turn presentation forms back into
  base letters. NFKC also turns lam-alef ligatures into ل + ا.
- Store it in `reference/`. It is used only for comparison.

## Method

1. Translate your own batch first, without looking at the reference.
2. Diff ours against theirs key by key, using `{english | ours | ref}` lines. Judge each line against
   the English: meaning, clarity, consistency, grammar with runtime values, then length.
3. Look for patterns. On Metro, the reference won on:
   - Number agreement. `<N> من الذخيرة` works for every N, but `<N> طلقة` is wrong
     for 3-10.
   - Clarity. `X مكان Y` is clearer than استبدل X بـY, which readers parse both ways.
   - Consistency. Every button hint was a noun.
   It lost on:
   - Context guesses. A bare "GAME" header in the controls menu became "جديدة".
   - Bidi bugs. The full stop after a Latin word that ends a line landed on the wrong side.
4. Turn each loss into a rule in the project glossary (or in this skill if it is
   general), and fix every affected line.
5. **Fix in your own words.** Never copy the reference's wording. It belongs to its
   translators. A shared phrase is only fine where the English leaves one obvious
   translation (نعم، رجوع، الإعدادات).

## Mine the layout, not the words

A working mod is a free measurement of the game's text boxes:
- If it pre-wraps (`<br>`), the longest line of each string bounds that box's width.
  Measure it with your own font metrics and reuse it as a per-key wrap width. The 90th
  percentile of each key group is a good default for keys it didn't wrap.
- If it pads lines with leading spaces, it is faking right alignment. Padded strings
  are panels that need it; unpadded multi-line ones (subtitles) are centred.
- Its font and config changes show which fields matter: texture indices, size fields,
  glyph-table layout. Diff its headers against the original before writing your own.
- Its archive entries show what the engine accepts, such as compression flags and
  package records. Compare your built index with it field by field **before** the first launch.
