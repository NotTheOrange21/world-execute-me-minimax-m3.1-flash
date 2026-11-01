#!/usr/bin/env python3
"""
parse_lyrics.py — bilingual LRC -> English-only lyric cues.

Rules (hard constraints from the brief):
  * classify every line as zh / en / mixed
  * only English is ever rendered; Chinese lines are semantic reference only
  * mixed lines: strip the Chinese characters, keep the Latin part
  * paired zh/en at the same timestamp: keep the English entry, keep its timestamp
  * a timestamp that only has Chinese -> no cue at all (never translate or invent)
  * output: lyrics_en.json  [{startTime, endTime, text, lang}]
  * self-check: /[\u4e00-\u9fff]/ must match 0 times in the output
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))

CJK        = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")
CJK_ONLY   = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
LATIN      = re.compile(r"[A-Za-z]")
TS         = re.compile(r"\[(\d+):(\d{1,2})(?:[.:](\d{1,3}))?\]")
META       = re.compile(r"^\s*(lyrics?|words?|composed|composed\s*by|arranged|mixed|music)\b.*[:：]", re.I)


def parse_time(m):
    mm, ss, frac = int(m.group(1)), int(m.group(2)), m.group(3)
    if frac is None:
        ms = 0
    elif len(frac) == 1:
        ms = int(frac) * 100
    elif len(frac) == 2:
        ms = int(frac) * 10
    else:
        ms = int(frac)
    return mm * 60 + ss + ms / 1000.0


def strip_cjk(s):
    # drop CJK ideographs + fullwidth punctuation, keep latin/digits/space
    s = CJK.sub("", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip(" \u3000\t\u00a0-—–·,，;；:：")


def clean_latin(s):
    s = s.replace("\u00a0", " ")
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip()


def main():
    src_path = os.path.join(HERE, "..", "world.execute(me);.lrc")
    if len(sys.argv) > 1:
        src_path = sys.argv[1]
    raw = open(src_path, encoding="utf-8").read()

    entries = []           # (time, text)
    for line in raw.splitlines():
        stamps = TS.findall(line)
        if not stamps:
            continue
        body = TS.sub("", line).strip()
        for m in TS.finditer(line):
            entries.append((parse_time(m), body))

    entries.sort(key=lambda e: (e[0], e[1]))

    kept, dropped_zh, dropped_meta, dropped_blank = [], 0, 0, 0
    for t, text in entries:
        if not text.strip():
            dropped_blank += 1
            continue
        if META.match(text) or text.strip().endswith("Mili") and " - " not in text and "：" in text:
            dropped_meta += 1
            continue
        has_cjk = bool(CJK_ONLY.search(text))
        has_latin = bool(LATIN.search(text))
        if has_cjk and not has_latin:
            dropped_zh += 1
            continue
        if has_cjk and has_latin:
            en = clean_latin(strip_cjk(text))
            if not en:
                dropped_zh += 1
                continue
            kept.append({"startTime": round(t, 3), "text": en, "lang": "mixed"})
        else:
            kept.append({"startTime": round(t, 3), "text": clean_latin(text), "lang": "en"})

    # drop the "Title - Artist" metadata line (keep the track title separately)
    title_lines = []
    kept2 = []
    for k in kept:
        if " - " in k["text"] and k["startTime"] == 0.0 and len(k["text"]) < 60:
            title_lines.append(k["text"])
            dropped_meta += 1
            continue
        kept2.append(k)
    kept = kept2

    # de-duplicate identical (time, text) pairs produced by repeated timestamps
    seen, uniq = set(), []
    for k in kept:
        key = (k["startTime"], k["text"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(k)
    kept = uniq

    # same timestamp, several English lines: keep them as one cue, joined
    merged = []
    for k in kept:
        if merged and abs(merged[-1]["startTime"] - k["startTime"]) < 1e-6:
            prev = merged[-1]["text"]
            cur = k["text"]
            if cur.lower().startswith(prev.lower()):
                # the second line already contains the first: keep the longer one
                merged[-1]["text"] = cur
            elif not prev.lower().startswith(cur.lower()):
                merged[-1]["text"] = (prev + " " + cur).strip()
            merged[-1]["lang"] = "mixed" if (merged[-1]["lang"] == "mixed" or k["lang"] == "mixed") else "en"
        else:
            merged.append(dict(k))
    kept = merged

    # end times: next cue start, clamped
    MAXD, MIND = 8.0, 1.1
    for i, k in enumerate(kept):
        if i + 1 < len(kept):
            e = min(kept[i + 1]["startTime"], k["startTime"] + MAXD)
        else:
            e = k["startTime"] + MAXD
        k["endTime"] = round(max(e, k["startTime"] + MIND), 3)

    # hard self-check: no CJK may survive
    bad = [k for k in kept if CJK_ONLY.search(k["text"])]
    if bad:
        for k in kept:
            k["text"] = strip_cjk(k["text"])
        bad = [k for k in kept if CJK_ONLY.search(k["text"])]
        if bad:
            raise SystemExit("CJK still present after cleaning: %r" % bad[:3])

    out = {
        "source": os.path.basename(src_path),
        "rules": "english-only rendering; chinese lines used as semantic reference only",
        "count": len(kept),
        "droppedChineseLines": dropped_zh,
        "droppedMetadataLines": dropped_meta,
        "droppedBlankLines": dropped_blank,
        "titleCredits": title_lines,
        "lines": kept,
    }
    with open(os.path.join(HERE, "lyrics_en.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    # independent verification straight off the written file
    blob = open(os.path.join(HERE, "lyrics_en.json"), encoding="utf-8").read()
    hits = CJK_ONLY.findall(blob)
    print(json.dumps({
        "englishCues": len(kept),
        "droppedChineseLines": dropped_zh,
        "droppedMetadataLines": dropped_meta,
        "cjkHitsInFile": len(hits),
        "titleCredits": title_lines,
        "first8": [(k["startTime"], k["text"]) for k in kept[:8]],
        "last6": [(k["startTime"], k["text"]) for k in kept[-6:]],
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
