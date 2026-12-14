"""Convert logical-order Arabic text into the visual order an LTR-only engine can draw.

For engines that render strings strictly left-to-right with no glyph shaping
(proven in No Man's Sky), we:
  1. wrap each paragraph ourselves (the game wraps a reversed string from its
     logical end, which stacks lines bottom-to-top),
  2. reshape letters into their contextual presentation forms (FB50-FEFF),
  3. reverse each line, keeping embedded LTR runs (Latin, digits, %VARS%,
     <IMG>X<> icons) intact and flipping <TAG>...<> colour spans so the opening
     tag still comes before the span's leftmost glyph.

Markup handled (NMS conventions; edit _TOKEN / _CUE / _NEWLINE for another engine):
  <IMG>NAME<> icons, %VAR% and printf %i/%d placeholders, <TAG>..<> colour
  spans, \\n and <NEWLINE> breaks, <DELAY>/<AUDIO> typewriter cues.

Usage:
  from arabic_visual import Metrics, to_visual
  m = Metrics("patched_font.ttf")          # advance widths for wrapping
  to_visual(arabic, max_em=17.0, metrics=m) # wrapped, shaped, reversed
  to_visual(arabic)                          # single line, no wrapping
Needs: pip install arabic-reshaper fonttools
"""
import re

import arabic_reshaper

_reshaper = arabic_reshaper.ArabicReshaper(configuration={
    "delete_harakat": True,
    "support_ligatures": True,
})

_MIRROR = str.maketrans("()[]{}<>«»", ")(][}{><»«")

# Atomic tokens that must never be reversed internally.
_TOKEN = re.compile(
    r"(?P<img><IMG>[^<]*<>)"
    r"|(?P<var>%[A-Za-z0-9_]+%(?:%(?![A-Za-z0-9_]+%))?|%[0-9.]*[dius](?![A-Za-z0-9_]*%))"  # "%AMOUNT%%" (a percentage) and printf "%i" stay whole
    r"|(?P<close><>)"
    r"|(?P<open><(?:[A-Z0-9_]+|%[A-Za-z0-9_]+%)>)"
    r"|(?P<ltr>[A-Za-z0-9](?:[A-Za-z0-9 .,:%+\-/'_]*[A-Za-z0-9%])?)"
)
_NEWLINE = re.compile(r"(\n|<NEWLINE>)")

IMG_EM = 1.2   # button/icon glyph width estimate
VAR_EM = 5.0   # %VAR% expands at runtime; assume a medium-length name


class Metrics:
    """Advance widths (in em) from the patched game font."""

    def __init__(self, font_path):
        from fontTools.ttLib import TTFont
        font = TTFont(font_path)
        cmap, hmtx, upm = font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm
        self._adv = {cp: hmtx[g][0] / upm for cp, g in cmap.items()}
        self._fallback = self._adv.get(ord("n"), 0.5)

    def width(self, word):
        """Width of one logical-order word (may contain tags/vars/icons)."""
        total = 0.0
        for kind, text in _tokens(word):
            if kind == "img":
                total += IMG_EM
            elif kind == "var":
                total += VAR_EM
            elif kind in ("rtl", "ltr"):
                shaped = _reshaper.reshape(text) if kind == "rtl" else text
                total += sum(self._adv.get(ord(c), self._fallback) for c in shaped)
        return total


def _tokens(line):
    """Yield (kind, text) in logical order. kind: img/var/open/close/ltr/rtl."""
    pos = 0
    for m in _TOKEN.finditer(line):
        if m.start() > pos:
            yield "rtl", line[pos:m.start()]
        yield m.lastgroup, m.group()
        pos = m.end()
    if pos < len(line):
        yield "rtl", line[pos:]


_ARABIC = re.compile("[؀-ۿﭐ-﷿ﹰ-﻿]")


def _visual_line(line):
    if not _ARABIC.search(line):
        return line  # pure LTR text (codes, number puzzles, Latin names) stays as-is
    toks = list(_tokens(line))
    # Pair each open tag with its close so we can swap them after reversal.
    stack, out = [], []
    for kind, text in toks:
        if kind == "open":
            stack.append(len(out))
            out.append(["open", text])
        elif kind == "close" and stack:
            out.append(["close", text, stack.pop()])
        elif kind == "close":
            out.append(["lit", text])  # stray "<>" in the source text
        else:
            out.append([kind, text])
    for i in stack:  # opening tags that never close
        out[i][0] = "lit"

    shaped = []
    for tok in out:
        kind, text = tok[0], tok[1]
        if kind == "rtl":
            text = _reshaper.reshape(text)[::-1].translate(_MIRROR)
        shaped.append([kind, text] + tok[2:])

    # Reverse token order; a span reads close..open afterwards, so the old
    # close position gets the open tag text and the old open gets "<>".
    open_text = {i: t[1] for i, t in enumerate(shaped) if t[0] == "open"}
    result = []
    for tok in reversed(shaped):
        kind = tok[0]
        if kind == "close":
            result.append(open_text[tok[2]])
        elif kind == "open":
            result.append("<>")
        else:
            result.append(tok[1])
    return "".join(result)


def _wrap(line, max_em, metrics):
    """Greedy word wrap in logical order; colour spans that cross a break are
    closed at the end of the line and reopened at the start of the next."""
    # Keep "- kzzkt -" static bursts whole: an opening lone dash sticks to the
    # next word, a closing one to the previous word.
    words, dash_open, glue_next = [], False, False
    for w in line.split(" "):
        lone = re.sub(r"<[^>]*>", "", _CUE.sub("", w)) in ("-", "–", "—")
        if glue_next:
            words[-1] += " " + w
            glue_next = False
        elif lone and dash_open and words:
            words[-1] += " " + w
            dash_open = False
        elif lone:
            words.append(w)
            dash_open = glue_next = True
        else:
            words.append(w)
    space = metrics.width(" ")
    lines, cur, cur_w = [], [], 0.0
    for word in words:
        w = metrics.width(word)
        if cur and cur_w + space + w > max_em:
            lines.append(" ".join(cur))
            cur, cur_w = [word], w
        else:
            cur_w += (space if cur else 0) + w
            cur.append(word)
    lines.append(" ".join(cur))

    fixed, carry = [], None
    for ln in lines:
        if carry:
            ln = carry + ln
        open_tag = None
        for kind, text in _tokens(ln):
            if kind == "open":
                open_tag = text
            elif kind == "close":
                open_tag = None
        carry = open_tag
        fixed.append(ln + "<>" if open_tag else ln)
    return fixed


# Invisible bidi controls: the game has no bidi engine and the font no glyphs.
_BIDI_CONTROLS = dict.fromkeys(map(ord, "\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u061c"))


# Typewriter cues. Dialogue/console text is revealed one character at a time in
# stored (left-to-right visual) order, so a pause left mid-line would freeze a
# reversed, half-typed line on screen. Hoist the cues to the start of their
# line: the line then pauses before appearing and types out in one quick sweep.
_CUE = re.compile(r"<(?:DELAY|AUDIO)>[^<]*<>")


def _hoist_cues(line):
    cues = _CUE.findall(line)
    if not cues:
        return line
    rest = _CUE.sub("", line).strip(" ")
    return "".join(reversed(cues)) + rest  # visual order is reversed; restore logical


def to_visual(text, max_em=None, metrics=None):
    parts = _NEWLINE.split(text.translate(_BIDI_CONTROLS))
    out = []
    for p in parts:
        if _NEWLINE.fullmatch(p):
            out.append(p)
        elif max_em and metrics:
            out.append("\n".join(_hoist_cues(_visual_line(ln)) for ln in _wrap(p, max_em, metrics)))
        else:
            out.append(_hoist_cues(_visual_line(p)))
    return "".join(out)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for s in ["لعب", "الكربون هو <FUEL>وقود التعدين<> الأساسي %AMOUNT% <IMG>SLASH<>",
              "حساسية النظر (mouse)"]:
        print(repr(to_visual(s)))
