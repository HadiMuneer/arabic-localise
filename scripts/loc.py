"""Arabic localisation workbench: progress, batching, merging, checks.

Run from the project root (the folder holding loc.json):
    python <skill>/scripts/loc.py <command> [args]

Commands
  init [SOURCE]            write a default loc.json (SOURCE = id->English json)
  status                   per-table counts and what is left
  todo N [--prefix P]      print the next N untranslated "id|English" lines
  lines N [--prefix P]     write unique, still-unmapped lines of the next N keys to
                           work/next.txt (lines already translated anywhere are
                           reused automatically into work/linemap_000_reuse.json)
  compose OUT.json         build {id: arabic} for every untranslated key whose
                           lines are all in work/linemap_*.json
  merge TABLE FILE...      merge {id: arabic} files into translations/TABLE.json,
                           checking markup; refuses to overwrite a different
                           existing Arabic value unless --force
  autofill                 fill keys whose English exactly matches a translated
                           string -> translations/99_autofill.json
  lookup TERM... [--contains]  show existing Arabic for English values
  check                    markup mismatches, stale English, leftover Latin words,
                           harakat, empty values, inconsistent term usage
  glyphs FONT [FONT...]    characters the translations need that the font lacks
                           (checks shaped presentation forms too)

loc.json keys (all optional except source):
  source         path to {id: English} json (flatten the game/app files into this)
  translations   folder of {id: {"en", "ar"}} tables      (default "translations")
  skip_prefixes  ids never translated, e.g. ["DNT_"]       (default [])
  markup         regex of tokens that must survive translation unchanged
"""
import glob
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

DEFAULT_MARKUP = (r"<IMG>[^<]*<>|<[^<>\s]*>|%[A-Za-z0-9_]+%|%[0-9.]*[sdifu]|"
                  r"\{[^{}\s]*\}|\$\{?[A-Za-z_][A-Za-z0-9_]*\}?|\\n|\n")
ROOT = Path.cwd()
CFG_PATH = ROOT / "loc.json"


def cfg():
    if not CFG_PATH.exists():
        sys.exit("no loc.json here - run `loc.py init <source.json>` first")
    c = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    c.setdefault("translations", "translations")
    c.setdefault("skip_prefixes", [])
    c.setdefault("markup", DEFAULT_MARKUP)
    return c


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, data):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def source(c):
    return load(ROOT / c["source"])


def tables(c):
    out = {}
    for f in sorted((ROOT / c["translations"]).glob("*.json")):
        out[f.stem] = load(f)
    return out


def done_map(c):
    d = {}
    for t in tables(c).values():
        for k, v in t.items():
            if isinstance(v, dict) and v.get("ar"):
                d[k] = v
    return d


def pending(c, prefix=None):
    src, done = source(c), done_map(c)
    keys = [k for k, v in src.items()
            if k not in done and isinstance(v, str) and v.strip()
            and not any(k.startswith(p) for p in c["skip_prefixes"])]
    if prefix:
        keys = [k for k in keys if k.startswith(prefix)]
    return src, keys


def linemaps():
    m = {}
    for f in sorted(glob.glob(str(ROOT / "work" / "linemap_*.json"))):
        m.update(load(f))
    return m


def opt(args, name):
    if name in args:
        i = args.index(name)
        val = args[i + 1]
        del args[i:i + 2]
        return val
    return None


# ---------------------------------------------------------------- commands

def cmd_init(args):
    if CFG_PATH.exists():
        sys.exit("loc.json already exists")
    save(CFG_PATH, {"source": args[0] if args else "work/english.json",
                    "translations": "translations", "skip_prefixes": [],
                    "markup": DEFAULT_MARKUP})
    (ROOT / "translations").mkdir(exist_ok=True)
    (ROOT / "work").mkdir(exist_ok=True)
    print("wrote loc.json; edit markup/skip_prefixes to match the project")


def cmd_status(args):
    c = cfg()
    src, keys = pending(c)
    skipped = sum(1 for k in src if any(k.startswith(p) for p in c["skip_prefixes"]))
    for name, t in tables(c).items():
        print(f"  {name}: {len(t)}")
    words = sum(len(src[k].split()) for k in keys)
    print(f"source {len(src)} ids | translated {len(done_map(c))} | skipped {skipped} | "
          f"left {len(keys)} (~{words} words)")
    by = Counter(re.split(r"[_.\-/]", k)[0] for k in keys)
    if by:
        print("left by prefix:", ", ".join(f"{p} {n}" for p, n in by.most_common(12)))


def cmd_todo(args):
    c = cfg()
    prefix = opt(args, "--prefix")
    src, keys = pending(c, prefix)
    print(f"# {len(keys)} left")
    for k in keys[:int(args[0]) if args else 50]:
        print(k + "|" + src[k].replace("\n", "\\n"))


def _line_examples(c):
    """English line -> most common Arabic line, from every translated key."""
    ex = defaultdict(Counter)
    for v in done_map(c).values():
        e, a = v["en"].split("\n"), v["ar"].split("\n")
        if len(e) == len(a):
            for le, la in zip(e, a):
                if le.strip() and la.strip():
                    ex[le][la] += 1
    return ex


def cmd_lines(args):
    c = cfg()
    prefix = opt(args, "--prefix")
    src, keys = pending(c, prefix)
    m, ex = linemaps(), _line_examples(c)
    reuse_path = ROOT / "work" / "linemap_000_reuse.json"
    reuse = load(reuse_path) if reuse_path.exists() else {}
    seen, out, n_reused = set(), [], 0
    for k in keys[:int(args[0]) if args else 300]:
        for line in src[k].split("\n"):
            if not line.strip() or line in m or line in seen:
                continue
            seen.add(line)
            if line in ex:
                reuse[line] = ex[line].most_common(1)[0][0]
                n_reused += 1
            else:
                out.append(line)
    save(reuse_path, reuse)
    (ROOT / "work" / "next.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(keys)} keys left; {len(out)} new lines -> work/next.txt; {n_reused} reused")
    print("next: write work/linemap_NNN.json {English line: Arabic line}, then `compose`")


def cmd_compose(args):
    c = cfg()
    src, keys = pending(c)
    m = linemaps()
    out, partial = {}, 0
    for k in keys:
        lines = src[k].split("\n")
        if all(l in m or not l.strip() for l in lines):
            out[k] = "\n".join(m.get(l, l) for l in lines)
        elif any(l in m for l in lines):
            partial += 1
    save(args[0], out)
    print(f"{len(out)} keys composed -> {args[0]}; {partial} partially covered")


def cmd_merge(args):
    c = cfg()
    force = "--force" in args
    args = [a for a in args if a != "--force"]
    name, files = args[0], args[1:]
    src = source(c)
    rx = re.compile(c["markup"])
    path = ROOT / c["translations"] / f"{name}.json"
    table = load(path) if path.exists() else {}
    others = {k: v for t, d in tables(c).items() if t != name for k, v in d.items()}
    problems = kept = 0
    for f in files:
        for k, ar in load(f).items():
            if k not in src:
                print(f"unknown id: {k}"); problems += 1; continue
            en = src[k]
            if Counter(rx.findall(en)) != Counter(rx.findall(ar)):
                print(f"markup mismatch {k}:\n  en {dict(Counter(rx.findall(en)))}\n"
                      f"  ar {dict(Counter(rx.findall(ar)))}")
                problems += 1
                continue
            old = table.get(k) or others.get(k)
            if old and old.get("ar") and old["ar"] != ar and not force:
                kept += 1  # never clobber a later hand fix with an old chunk
                continue
            table[k] = {"en": en, "ar": ar}
    save(path, table)
    print(f"{path.name}: {len(table)} strings, {problems} problems"
          + (f", {kept} existing values kept (use --force to overwrite)" if kept else ""))


def cmd_autofill(args):
    c = cfg()
    out = ROOT / c["translations"] / "99_autofill.json"
    tr = {}
    for name, t in tables(c).items():
        if name != "99_autofill":
            tr.update(t)
    by_en, by_lower = {}, {}
    for v in tr.values():
        if v.get("ar"):
            by_en.setdefault(v["en"], v["ar"])
            by_lower.setdefault(v["en"].lower(), v["ar"])  # Arabic has no case: PLAY = Play
    src, fill = source(c), {}
    for k, e in src.items():
        if k in tr or not isinstance(e, str) or any(k.startswith(p) for p in c["skip_prefixes"]):
            continue
        ar = by_en.get(e) or by_lower.get(e.lower())
        if ar:
            fill[k] = {"en": e, "ar": ar}
    save(out, fill)
    print(f"{out.name}: {len(fill)} strings")


def cmd_lookup(args):
    c = cfg()
    contains = "--contains" in args
    terms = [a for a in args if a != "--contains"]
    done = done_map(c)
    for t in terms:
        tl = t.lower()
        hits = Counter(v["ar"] for v in done.values()
                       if (tl in v["en"].lower() if contains else v["en"].strip().lower() == tl))
        print(f"{t} => " + (" | ".join(f"{a} ({n})" for a, n in hits.most_common(5)) or "-"))


_HARAKAT = re.compile("[ً-ْٰ]")
_LATIN_WORD = re.compile(r"\b[a-z]{4,}\b")


def cmd_check(args):
    c = cfg()
    src, rx = source(c), re.compile(c["markup"])
    issues, harakat = Counter(), 0
    for name, t in tables(c).items():
        for k, v in t.items():
            ar, en = v.get("ar", ""), v.get("en", "")
            harakat += bool(_HARAKAT.search(ar))
            tag = None
            if not ar.strip():
                tag = "empty"
            elif k in src and src[k] != en:
                tag = "stale (English changed since translation)"
            elif Counter(rx.findall(en)) != Counter(rx.findall(ar)):
                tag = "markup mismatch"
            elif _LATIN_WORD.search(rx.sub("", ar)) and re.search("[؀-ۿ]", ar):
                tag = "leftover lowercase Latin word (may be intentional)"
            if tag:
                issues[tag] += 1
                if issues[tag] <= 5:
                    print(f"[{tag}] {name}:{k}\n  en: {en[:120]!r}\n  ar: {ar[:120]!r}")
    # Same short English term translated several ways = glossary drift.
    var = defaultdict(Counter)
    for v in done_map(c).values():
        if len(v["en"].split()) <= 3 and v["en"].strip():
            var[v["en"].strip().lower()][v["ar"].strip()] += 1
    drift = {e: a for e, a in var.items() if len(a) > 1}
    for e, a in sorted(drift.items(), key=lambda x: -sum(x[1].values()))[:15]:
        print(f"[term variants] {e!r}: " + " | ".join(f"{x} ({n})" for x, n in a.most_common(4)))
    print("summary:", dict(issues) or "no problems", f"| {len(drift)} short terms with variants"
          f" | {harakat} strings contain harakat (fine if the build strips them)")


def cmd_glyphs(args):
    from fontTools.ttLib import TTFont
    c = cfg()
    raw = "--raw" in args  # native-RTL engines render the logical text as-is
    args = [a for a in args if a != "--raw"]
    texts = [v["ar"] for v in done_map(c).values()]
    if not raw:
        try:  # LTR-only engines render the shaped, reversed visual text
            sys.path.insert(0, str(Path(__file__).parent))
            from arabic_visual import to_visual
            texts = [to_visual(t) for t in texts]
        except ImportError:
            print("(arabic_reshaper not installed: checking unshaped text only)")
    need = Counter(ch for t in texts for ch in t if ord(ch) > 0x7F)
    for f in args:
        cmap = TTFont(f).getBestCmap()
        miss = {ch: n for ch, n in need.items() if ord(ch) not in cmap}
        print(f"{f}: {len(need)} non-ASCII chars used, {len(miss)} missing"
              + ("".join(f"\n  U+{ord(ch):04X} {ch!r} x{n}" for ch, n in
                         sorted(miss.items(), key=lambda x: -x[1])[:40])))


COMMANDS = {n[4:]: f for n, f in globals().items() if n.startswith("cmd_")}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    COMMANDS[sys.argv[1]](sys.argv[2:])
