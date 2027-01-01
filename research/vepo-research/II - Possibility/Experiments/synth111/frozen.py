from group import *
from pair_index import PairIndex
for tag in ['021','402','513','604','615']:
    spec,ids,g,m,n=load(tag)
    w=Counter()
    t=PairIndex(n,ids,g,m,w)
    if t.plan:
        assert t.lower==spec['expected']
        x=json.loads(Path(__import__('trace_index').__file__).with_name('routing_witnesses.json').read_bytes())[tag][0]
        anchors=list(map(t.anchor,t.addresses(x)))
        masks=direct(t,g,m,x)
        for name,i in ids.items():assert not masks[i]&(x^anchors[t.side(name,x)])
    print(tag,w,t.plan and t.plan.report(),t.d.visits,len(t.d.nodes),len(t.d.ops))
