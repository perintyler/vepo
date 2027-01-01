from suffix892 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['stage'],r.get('error'),r.get('volume'))
    for s in r.get('queries',[]):
        print(s['stage'],s.get('lo'),s.get('hi'),s.get('raw'),len(s.get('steps',())),s.get('packing'),s.get('forecast'),s.get('forward'),s.get('reverse'))
