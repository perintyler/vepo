from reuse903 import *
for z in map(json.loads,(E/'main.log').read_text().splitlines()):
    w=z['work']
    print(z['key'],z['filtering'],z.get('error',''),z.get('answer'),z['visible'],w['width'],w.get('assignment'),w.get('degree'),w.get('pairs'))
