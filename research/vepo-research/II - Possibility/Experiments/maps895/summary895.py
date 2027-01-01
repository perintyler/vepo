from cert895 import *
for z in map(json.loads,(E/'rerun.log').read_text().splitlines()):
    print(z['key'],z['counts'],len(z['unknown']),z['work'])
