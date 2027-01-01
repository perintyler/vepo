from panel840 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['j'],r['tag'],r.get('unknown'),r['rank']['start'],r['rank']['top'][0],r['branches'],r['work'])
