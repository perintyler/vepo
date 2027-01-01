from panel859 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r.get('unknown'),r['work'].get('writes'),len(r.get('hist',{})),r.get('mid'),*[round(r[t]/r['total'],6) for t in ['physical','gap','holes'] if t in r],r.get('interval',0)-r.get('mid',0))
