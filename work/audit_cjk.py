import os, re, io, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
MV = os.path.join(ROOT, "mv")
files = ["index.html", "compositions/stage.html", "compositions/captions.html",
         "compositions/events.html",
         "compositions/overlay.html", "assets/beatgrid.js", "assets/lyrics.js", "design.md"]
print("=== CJK scan (python, authoritative) ===")
total = 0
for f in files:
    p = os.path.join(MV, f)
    with io.open(p, encoding="utf-8") as fh:
        txt = fh.read()
    hits = CJK.findall(txt)
    total += len(hits)
    print("  %-30s %d CJK" % (f, len(hits)))
lrc_path = os.path.join(ROOT, "world.execute(me);.lrc")
if os.path.exists(lrc_path):
    with io.open(lrc_path, encoding="utf-8") as fh:
        lrc = fh.read()
    print("  %-30s %d CJK  (the ORIGINAL bilingual lrc, reference only)" % ("world.execute(me);.lrc", len(CJK.findall(lrc))))
print("  TOTAL CJK in the rendered project: %d" % total)

print()
print("=== every distinct visible text string in the composition ===")
seen = set()
for f in files[:4]:
    with io.open(os.path.join(MV, f), encoding="utf-8") as fh:
        txt = fh.read()
    # strip script/style blocks
    txt = re.sub(r"<script.*?</script>", " ", txt, flags=re.S)
    txt = re.sub(r"<style.*?</style>", " ", txt, flags=re.S)
    for m in re.finditer(r">([^<>]+)<", txt):
        s = " ".join(m.group(1).split())
        if s:
            seen.add(s)
for s in sorted(seen):
    flag = "  <-- CJK!" if CJK.search(s) else ""
    print("   %r%s" % (s, flag))
print("total distinct visible strings: %d" % len(seen))
if total:
    sys.exit(1)
