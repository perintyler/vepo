from union857 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r['bound'],r['total'],r['edges'],len(r['hard']),sorted(r['hard'],reverse=True)[:9])
