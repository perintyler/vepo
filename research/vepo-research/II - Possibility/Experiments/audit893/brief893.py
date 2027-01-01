from verify893 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    a=r['audit']
    print(r['key'],r['query'],r['diffs'],r['contrast'],a['middle']['image'],a['boundaries'],a['images'],a['versions'],a['checks'],a['work'])
