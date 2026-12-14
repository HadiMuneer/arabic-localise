"""HarfBuzz + FreeType glyph rendering for bitmap-font atlases.

Pre-shaped (presentation-form) text drawn without a shaping engine loses dots and marks
in fonts that build letters from base + mark glyphs (Noto, most modern fonts). Here
each presentation form is produced by real shaping of its base letter in context
(ZWJ before/after), so dots, marks and the font's own joins are kept.

  g = Glyphs(font_path, px)
  img, left, top, adv = g.render(ch)    # img: PIL 'L'; left/top relative to pen/baseline
"""
import unicodedata
import numpy as np
import freetype
import uharfbuzz as hb
from PIL import Image

ZWJ = '‍'
FORM = {'<initial>': (False, True), '<medial>': (True, True), '<final>': (True, False),
        '<isolated>': (False, False)}


class Glyphs:
    def __init__(self, path, px, variations=None):
        self.px = px
        blob = hb.Blob.from_file_path(path)
        self.font = hb.Font(hb.Face(blob)); self.font.scale = (px * 64, px * 64)
        if variations:
            self.font.set_variations(variations)
        self.ft = freetype.Face(path); self.ft.set_pixel_sizes(0, px)
        if variations:
            try:
                axes = {a.tag: a for a in self.ft.get_variation_info().axes}
                self.ft.set_var_design_coords([variations.get(t, a.default) for t, a in axes.items()])
            except Exception:
                pass
        self.asc = self.ft.size.ascender / 64

    def _context(self, ch):
        dec = unicodedata.decomposition(ch).split()
        if dec and dec[0] in FORM:
            before, after = FORM[dec[0]]
            base = ''.join(chr(int(x, 16)) for x in dec[1:])
            return (ZWJ if before else '') + base + (ZWJ if after else ''), True
        return ch, ord(ch) >= 0x0600

    def shape(self, text, rtl):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        if rtl:
            buf.direction = 'rtl'; buf.script = 'Arab'
        hb.shape(self.font, buf, {'kern': True, 'liga': True})
        return buf.glyph_infos, buf.glyph_positions

    def render(self, ch):
        text, rtl = self._context(ch)
        infos, pos = self.shape(text, rtl)
        zwj = self.font.get_nominal_glyph(0x200D)
        # drop the ZWJ's own glyph/advance; keep marks attached to the letter
        items = [(i, p) for i, p in zip(infos, pos)
                 if text[i.cluster] != ZWJ or (zwj is None and False)]
        items = [(i, p) for i, p in items if text[i.cluster] != ZWJ]
        if not items:
            return None, 0, 0, 0
        # lay out glyphs in visual order (HarfBuzz already returns visual order)
        pen = 0; parts = []
        for i, p in items:
            self.ft.load_glyph(i.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_NORMAL)
            g = self.ft.glyph; bm = g.bitmap
            arr = np.array(bm.buffer, np.uint8).reshape(bm.rows, bm.width) if bm.rows and bm.width else None
            x = pen + p.x_offset / 64 + g.bitmap_left
            y = -(p.y_offset / 64) - g.bitmap_top        # top relative to baseline (down = +)
            if arr is not None:
                parts.append((arr, x, y))
            pen += p.x_advance / 64
        adv = round(pen)
        if not parts:
            return None, 0, 0, adv
        x0 = int(np.floor(min(px for _, px, _ in parts))); y0 = int(np.floor(min(py for _, _, py in parts)))
        x1 = int(np.ceil(max(px + a.shape[1] for a, px, _ in parts)))
        y1 = int(np.ceil(max(py + a.shape[0] for a, _, py in parts)))
        canvas = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for a, px, py in parts:
            ox, oy = int(round(px)) - x0, int(round(py)) - y0
            h, w = a.shape
            sub = canvas[oy:oy + h, ox:ox + w]
            canvas[oy:oy + h, ox:ox + w] = np.maximum(sub, a[:sub.shape[0], :sub.shape[1]])
        return Image.fromarray(canvas), x0, y0, adv

    def has(self, ch):
        text, _ = self._context(ch)
        return all(self.font.get_nominal_glyph(ord(c)) for c in text if c != ZWJ)


def draw_visual(glyphs, visual_text, fill=255):
    """Draw a visual-order string glyph by glyph, exactly as the engine would."""
    gl = [glyphs.render(c) for c in visual_text]
    w = sum(g[3] for g in gl) + 20; h = int(glyphs.px * 2.2)
    img = Image.new('L', (w, h)); x = 10; base = int(glyphs.px * 1.4)
    for im, l, t, adv in gl:
        if im is not None:
            img.paste(fill, (x + l, base + t), im)
        x += adv
    return img
