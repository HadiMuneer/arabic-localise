"""Re-time video subtitles from the actual speech.

The <time=ms> cues in the string table (2033\\intro etc.) are never shown in the English
game and do not match the audio. Transcribe the soundtrack (content/sounds.us/2033/<name>.vba)
with word timestamps, align each English cue's words to the spoken words, and write
work/<name>_timing.json = [[start_ms, end_ms], ...] (one per cue, in cue order).

  ~/ai-presentation-coach/.venv/Scripts/python.exe -I tools/align_video_subs.py
"""
import json, os, re, sys, difflib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, 'tools')
import lng

B = chr(92)
EN = dict(lng.read('orig/stable_us.lng')['entries'])
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())


def cues(text):
    parts = re.split(r'<time=(\d+)>', text); out = []
    times = [int(t) for t in parts[1::2]]; texts = parts[2::2]
    for i, (t, x) in enumerate(zip(times, texts)):
        if x.strip():
            out.append((t, times[i + 1] if i + 1 < len(times) else t + 6000, x.strip()))
    return out


def main():
    from faster_whisper import WhisperModel
    m = WhisperModel('large-v3', device='cuda', compute_type='float16')
    for name in ('intro', 'outro_good', 'outro_bad'):
        cs = cues(EN['2033' + B + name])
        segs, _ = m.transcribe('work/audio/%s.ogg' % name, language='en', word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
        words = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
        cw = []                                   # (cue index, normalised word)
        for i, (_, _, t) in enumerate(cs):
            cw += [(i, w) for w in re.findall(r"[a-z0-9']+", t.lower())]   # split on -- too
        sm = difflib.SequenceMatcher(None, [w for _, w in cw], [w for w, _, _ in words], autojunk=False)
        per = {}
        for a, b, size in sm.get_matching_blocks():
            for k in range(size):
                per.setdefault(cw[a + k][0], []).append((words[b + k][1], words[b + k][2]))
        hits = {}
        for ci, ts in per.items():                # keep the biggest run of words with gaps < 2 s
            ts.sort(); runs = [[ts[0]]]           # (a stray one-word match elsewhere must not stretch the cue)
            for t in ts[1:]:
                if t[0] - runs[-1][-1][1] < 2.0: runs[-1].append(t)
                else: runs.append([t])
            r = max(runs, key=len); hits[ci] = (r[0][0], r[-1][1])
        timing = []
        for i, (t0, t1, txt) in enumerate(cs):
            if i in hits:
                s, e = hits[i]; timing.append([int(s * 1000) - 150, int(e * 1000) + 400])
            else:
                timing.append(None)
        # fill gaps (unmatched cues) by interpolating between neighbours, keep cues from overlapping
        for i, t in enumerate(timing):
            if t is None:
                prev_end = timing[i - 1][1] if i and timing[i - 1] else cs[i][0]
                timing[i] = [prev_end + 100, prev_end + 100 + (cs[i][1] - cs[i][0])]
        for i, (_, _, txt) in enumerate(cs):      # a cue needs ~0.33 s per word; grow it backwards, not into the previous cue
            need = max(1200, 330 * len(txt.split()))
            if timing[i][1] - timing[i][0] < need:
                floor = timing[i - 1][1] + 50 if i else 0
                timing[i][0] = max(floor, timing[i][1] - need)
        for i in range(len(timing) - 1):
            if timing[i][1] > timing[i + 1][0]:
                timing[i][1] = timing[i + 1][0] - 50
        json.dump(timing, open('work/%s_timing.json' % name, 'w'))
        matched = sum(1 for i in range(len(cs)) if i in hits)
        print(name, 'cues', len(cs), 'matched', matched,
              'shift examples (old->new s):', [(round(cs[i][0] / 1000, 1), round(timing[i][0] / 1000, 1)) for i in range(min(4, len(cs)))])


if __name__ == '__main__':
    main()
