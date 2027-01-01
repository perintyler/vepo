from split876 import *
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    a=r['a'];b=r['b']
    print(r['key'],a['V'],a['hidden'],a['parts'],a['max_hidden'],a['degree'],a['branches'],b['branches'])
