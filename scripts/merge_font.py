"""Merge Arabic glyphs (base block + presentation forms) into an existing TTF.

For engines that only draw glyphs present in their own font. Copies every
glyph in U+0600-06FF, FB50-FDFF and FE70-FEFF from an Arabic font (Noto Sans
Arabic, OFL - ship its OFL.txt with the mod) into the target font, scaled to
the target's units-per-em.

Usage: python merge_font.py TARGET.ttf NotoSansArabic-Regular.ttf OUT.ttf [--boost 1.1]
  --boost  extra scale; Arabic reads small next to Latin at the same em size.
Needs: pip install fonttools.  TrueType (glyf) targets only; for CFF/OTF
fonts convert first or pick an engine fallback-font setting instead.
"""
import sys
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

RANGES = [(0x0600, 0x06FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)]


def merge(dst_path, src_path, out_path, boost=1.1):
    dst, src = TTFont(dst_path), TTFont(src_path)
    if "glyf" not in dst:
        sys.exit(f"{dst_path}: not a TrueType-outline font")
    scale = dst["head"].unitsPerEm / src["head"].unitsPerEm * boost
    src_glyphs, src_cmap = src.getGlyphSet(), src.getBestCmap()
    glyf, hmtx = dst["glyf"], dst["hmtx"]
    added = {}
    for cp, gname in sorted(src_cmap.items()):
        if not any(lo <= cp <= hi for lo, hi in RANGES):
            continue
        new = f"ar_{cp:04X}"
        rec = DecomposingRecordingPen(src_glyphs)
        src_glyphs[gname].draw(rec)
        pen = TTGlyphPen(None)
        rec.replay(TransformPen(pen, (scale, 0, 0, scale, 0, 0)))
        glyf[new] = pen.glyph()
        glyf[new].recalcBounds(glyf)
        adv = round(src["hmtx"][gname][0] * scale)
        hmtx[new] = (adv, glyf[new].xMin if glyf[new].numberOfContours else 0)
        added[new] = cp
    dst.setGlyphOrder(list(glyf.glyphOrder))
    for table in dst["cmap"].tables:
        if table.isUnicode() and table.format in (4, 12):
            for name, cp in added.items():
                table.cmap[cp] = name
    for tag in ("hdmx", "VDMX", "LTSH"):  # stale device tables break some loaders
        if tag in dst:
            del dst[tag]
    if "post" in dst and dst["post"].formatType == 3.0:
        dst["post"].formatType = 2.0
        dst["post"].extraNames, dst["post"].mapping = [], {}
    dst["maxp"].numGlyphs = len(dst.getGlyphOrder())
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    dst.save(out_path)
    return len(added)


if __name__ == "__main__":
    a = sys.argv[1:]
    boost = 1.1
    if "--boost" in a:
        i = a.index("--boost"); boost = float(a[i + 1]); del a[i:i + 2]
    if len(a) != 3:
        sys.exit(__doc__)
    print(f"+{merge(*a, boost=boost)} glyphs -> {a[2]}")
