import json, io, sys
f = sys.argv[1] if len(sys.argv) > 1 else 'work/check8.json'
d = json.load(io.open(f))
print('CHECK overall ok:', d.get('ok'))
for k in ('lint','runtime','layout','motion','contrast','craft','audio'):
    print('  %-9s err=%s warn=%s info=%s' % (k, d[k].get('errorCount'), d[k].get('warningCount'), d[k].get('infoCount')))
for f2 in d['craft'].get('findings', [])[:6]:
    print('   craft:', f2.get('text'), f2.get('seconds'))
for f2 in d['lint'].get('findings', [])[:10]:
    print('   lint :', f2.get('code'), '-', str(f2.get('message'))[:90])
