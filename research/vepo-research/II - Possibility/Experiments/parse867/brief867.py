from audit867 import *
tot=Counter()
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    w=r['work']
    col=dict(states=r['states'],images=r['images'],files=w['paths'],versions=r['versions'],logical=w['logical'],
             bytes=w['source_bytes'],rows=w['records'],**r['checks'])
    tot.update(col)
    assert w['source_bytes']==w['summary_bytes']<=w['materialize']
    print(r['key'],*col.values())
print(dict(tot))
