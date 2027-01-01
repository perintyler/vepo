from verify900 import *
from collections import Counter
total=Counter()
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    a=r['audit']
    print(r['key'],r['tag'],r['prices'],r['changed'],a['boundaries'],a['images'],a['versions'],a['middle']['image'])
    total.update(a['work'])
    total.update({t:a[t] for t in ['boundaries','images','versions']})
print(total)
