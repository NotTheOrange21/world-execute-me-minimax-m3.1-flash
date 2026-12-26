import io, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MV = os.path.join(ROOT, "mv")

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
p = os.path.join(MV, "compositions", "captions.html")
txt = io.open(p, encoding="utf-8").read()
for m in CJK.finditer(txt):
    a = max(0, m.start()-120); b = min(len(txt), m.end()+80)
    print("HIT %r at %d" % (m.group(0), m.start()))
    print("   ctx: %r" % txt[a:b])
    print("   line: %d" % (txt[:m.start()].count("\n")+1))
