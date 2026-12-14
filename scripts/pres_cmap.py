"""Give an Arabic font cmap entries for every presentation form (U+FB50-FDFF, U+FE70-FEFF)
by resolving its own GSUB init/medi/fina/isol (+ lam-alef ligatures).

Needed when pre-shaped text (path B) is rendered by a tool without a shaping engine
(e.g. PIL without raqm) and the font maps only base letters.

  python -I pres_cmap.py IN.ttf OUT.ttf
"""
import sys, unicodedata
from fontTools.ttLib import TTFont

FEAT = {'<initial>': 'init', '<medial>': 'medi', '<final>': 'fina', '<isolated>': 'isol'}


def lookups_for(gsub, tag):
    out = []
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == tag:
            out += [gsub.LookupList.Lookup[i] for i in fr.Feature.LookupListIndex]
    return out


def subtables(lk):
    for st in lk.SubTable:
        if lk.LookupType == 7:
            st = st.ExtSubTable
        yield st


def single(gsub, tag, g):
    for lk in lookups_for(gsub, tag):
        for st in subtables(lk):
            if hasattr(st, 'mapping') and g in st.mapping:
                r = st.mapping[g]
                if isinstance(r, list):          # multiple substitution: usable only if 1 glyph
                    if len(r) != 1:
                        continue
                    r = r[0]
                return r
    return None


def ligature(gsub, comps):
    for tag in ('rlig', 'liga', 'calt'):
        for lk in lookups_for(gsub, tag):
            for st in subtables(lk):
                if hasattr(st, 'ligatures') and comps[0] in st.ligatures:
                    for lig in st.ligatures[comps[0]]:
                        if lig.Component == comps[1:]:
                            return lig.LigGlyph
    return None


def main(src, dst):
    f = TTFont(src)
    cm = f.getBestCmap(); gsub = f['GSUB'].table
    added = missing = 0
    for cp in list(range(0xFB50, 0xFDFF)) + list(range(0xFE70, 0xFEFF)):
        if cp in cm:
            continue
        dec = unicodedata.decomposition(chr(cp)).split()
        if not dec or dec[0] not in FEAT:
            continue
        tag, bases = FEAT[dec[0]], [int(x, 16) for x in dec[1:]]
        if any(b not in cm for b in bases):
            missing += 1; continue
        if len(bases) == 1:
            g = cm[bases[0]] if tag == 'isol' else single(gsub, tag, cm[bases[0]])
            if tag == 'isol':
                g = single(gsub, 'isol', g) or g
        else:  # lam-alef: lam in init/medi form + alef in fina form
            lam_tag = 'init' if tag == 'isol' else 'medi'
            lam = single(gsub, lam_tag, cm[bases[0]]) or cm[bases[0]]
            alef = single(gsub, 'fina', cm[bases[1]]) or cm[bases[1]]
            g = ligature(gsub, [lam, alef]) or ligature(gsub, [cm[bases[0]], cm[bases[1]]])
        if g:
            for t in f['cmap'].tables:
                if t.isUnicode():
                    t.cmap[cp] = g
            added += 1
        else:
            missing += 1
    f.save(dst)
    print('added', added, 'unresolved', missing)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
