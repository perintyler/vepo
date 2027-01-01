from panel860 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r.get('unknown'),r['work'].get('gates'),r['work'].get('limbs'),r['work'].get('storage'),len(r.get('hist',{})),r.get('mid'),*[round(r[t]/r['total'],6) for t in ['physical','gap','holes'] if t in r],r.get('interval',0)-r.get('mid',0))
prev={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'fibers859/main.log').read_text().splitlines())}
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    p=prev[r['key'],r['tag']]
    if 'hist' in p:assert p['hist']==r['hist']
