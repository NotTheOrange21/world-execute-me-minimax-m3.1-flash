#!/usr/bin/env python3
"""build_counting_events.py - one giant numeral per beat of the counting line.

The line "Ein Dos Trois Ne Fem Liu" is sung one word per beat; the alignment
stage (work/align_lyrics.py) has already split it into per-beat cues, so the
visuals are generated from exactly the same timestamps - the numeral and the
caption land on the same beat.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

ly = json.load(open(os.path.join(HERE, "lyrics_en.json")))
ev = json.load(open(os.path.join(HERE, "events.json")))

WORDS = {"ein": "EIN", "dos": "DOS", "trois": "TROIS", "ne": "NE", "fem": "FEM", "liu": "LIU"}
count_cues = [c for c in ly["lines"] if c["text"].strip().lower() in WORDS]
print("counting cues found: %d" % len(count_cues))

ev = [e for e in ev if e.get("kind") != "bigcount"]
ev = [e for e in ev if not (e.get("k") == "COUNT")]

# the numerals build a row across the frame: each one lands on its beat and
# stays, so the count reads 1..6 left to right
last_cue = count_cues[-1]["startTime"] if count_cues else 0
for i, c in enumerate(count_cues):
    w = WORDS[c["text"].strip().lower()]
    ev.append({
        "s": round(c["startTime"], 3),
        "d": round(max(0.85, last_cue + 1.5 - c["startTime"]), 3),
        "p": "C",
        "kind": "bigcount",
        "num": str(i + 1),
        "text": w,
        "slot": i,
    })

stop = ly["lines"][-1]["startTime"]
for e in ev:
    if e.get("kind") == "bigstamp" and e.get("text") == "EXECUTION":
        e["s"] = round(stop, 3)
        e["d"] = 2.2
    if e.get("kind") == "bigstamp" and e.get("text") == "TRAPPED IN LOVE":
        e["s"] = 177.0
        e["d"] = 3.4
        e["big"] = 1

ev.sort(key=lambda e: (e["s"], e.get("p", "")))
json.dump(ev, open(os.path.join(HERE, "events.json"), "w"), ensure_ascii=False, indent=1)
print("events now: %d" % len(ev))
print("counting numerals at: %s" % ", ".join("%.3f(%s)" % (c["startTime"], c["text"]) for c in count_cues))
print("final EXECUTION stamp at %.3f" % stop)
