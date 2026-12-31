# Draw the print-and-play cards: python3 tools/print/make.py [set ...]
import sys, json, importlib
import kit
MODS = ['battle', 'missions', 'stars', 'planets', 'tiles', 'crew']
only = sys.argv[1:]
for m in MODS:
    if not only or m in only: importlib.import_module(m).make()
p = kit.SITE + 'print/play/sets.js'
try: old = {s['k']: s for s in json.loads(open(p).read().split('=', 1)[1].rstrip(';\n '))}
except Exception: old = {}
old.update({s['k']: s for s in kit.SETS}); open(p, 'w').write('window.PRINTPLAY = ' + json.dumps(list(old.values()), ensure_ascii=False, separators=(',', ':')) + ';\n')
print(sum(len(s['c']) for s in old.values()), 'cards in all')
