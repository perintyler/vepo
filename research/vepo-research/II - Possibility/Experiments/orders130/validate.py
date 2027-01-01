from fixed import *
from order_space import OrderSpace
E=Path(__file__).resolve().parent
cached=json.loads((E/'cached.json').read_bytes())
replay=json.loads((E/'replay.json').read_bytes())['021']
for field in ('plan','proposals','refs','accepted','rank','observer','space_work'):
    assert cached['021'][field]==replay[field]
for tag,r in cached.items():
    f,_,L=get(tag)
    p=plan(tag)
    space=OrderSpace(sorted(p['order']),f.a,f.b,p)
    rank,order,att=space.sample(Random(12901))
    assert (rank,order,att,space.size)==(r['rank'],r['plan']['order'],r['attempts'],r['proposals'])
    assert r['accepted'] and r['peak']==L
    print(tag,att,space.work['work'],r['observer'])
