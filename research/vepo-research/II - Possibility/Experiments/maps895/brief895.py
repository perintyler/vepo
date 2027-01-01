from maps895 import *
for z in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(z['key'],z['counts'],len(z['unknown']),z['work'])
