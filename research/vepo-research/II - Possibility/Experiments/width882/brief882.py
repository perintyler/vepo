from width882 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['sign'],r['tag'],r['width'],r['cap'],r['max_weight'],r.get('at','ok'),r['allocated'],r.get('static'),len(r.get('layers',[])),r.get('cuts','-'))
