# arabic-localise

A [Claude Code](https://claude.com/claude-code) skill for localising games, mods, apps,
websites and other software into natural, native-quality Arabic, end to end:
extracting strings, batch translation with a glossary, protecting markup and
placeholders, building/installing, and making Arabic render correctly (shaping,
right-to-left order, wrapping, fonts) even in engines with no RTL support.

## Contents

- `SKILL.md` – the workflow Claude follows
- `scripts/` – `loc.py` (project tracker: status/todo/compose/merge/check…),
  `arabic_visual.py` (shaping + visual reordering for LTR-only engines),
  `merge_font.py`, `pres_cmap.py`, `hbrender.py`, `align_video_subs.py`
- `references/` – style guide, rendering notes, compare-with-reference method,
  case studies (No Man's Sky, Metro 2033)
- `assets/GLOSSARY_TEMPLATE.md`

## Install

```sh
git clone https://github.com/HadiMuneer/arabic-localise ~/.claude/skills/arabic-localise
```

Then ask Claude Code something like "translate my game to Arabic".

For manga and comics, install the companion skill
[manga-arabic](https://github.com/HadiMuneer/manga-arabic).

## License

MIT, see [LICENSE](LICENSE).
