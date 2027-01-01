from check879 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    a=r['audit']
    print(r['key'],a['middle']['image'],a['boundaries'],a['images'],a['versions'],a['checks'],a['work'])
