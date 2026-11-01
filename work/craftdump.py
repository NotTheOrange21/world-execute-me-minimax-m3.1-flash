import json, io
d = json.load(io.open('work/check6.json'))
for f in d['craft']['findings']:
    print('-', f['code'], '|', f['text'], '|', round(f['seconds'], 3), 's, floor', f['floorSeconds'], '| needs', round(0.5 + 0.3*f['words'], 2), '|', f['selector'], '| t=', f['time'])