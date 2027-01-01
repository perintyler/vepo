from hidden809 import *
E=Path(__file__).parent
for l in (E/'panel.log').read_text().splitlines():
    r=json.loads(l)
    print(r['key'],r['price'],r['pairs'],r.get('unknown',''),r['work']['max'],r['work']['cells809'],r.get('variables'),r.get('types'),r.get('offset'))
