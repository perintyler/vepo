from policy import *
def run(folders):
    records=json.loads((E/'records.json').read_bytes())
    controls=load('integrity144','integrity')
    policy=load('sensitivity149','output')
    atomic=load('atomic148','cached')
    print('totals')
    for mode in ['lex','line','exact','arity','path']:
        entries=[v[mode] for v in policy.values()]
        print(mode,sum(bool(r['atomic']) for r in entries),sum(r['atomic'] for r in entries),sum(any(x.bit_count()>1 for x in r['units']) for r in entries),sum(len(r['units']) for r in entries))
    for tag,r,a,b in cases143(folders):
        rec=policy[tag]
        if rec['exact']['atomic']==0:continue
        index={p:1<<i for i,p in enumerate(controls[tag]['paths'])}
        seq=list(accumulate((sum(index[p] for p in y) for y in atomic[tag]['batches']),or_,initial=0))
        rank={p:i for i,B in enumerate(atomic[tag]['batches']) for p in B}
        side=[endpoint(x,records,'exact') for x in [a,b]]
        providers,keep,edges,exempt=graph(side,index)
        examples=set()
        affected=set()
        for d in keep:
            n,p,c=d
            old,new=providers[n]
            if old==new:continue
            olduse=d in side[0][1]
            newuse=d in side[1][1]
            moved=bool(old and new and old[0]!=new[0])
            edge=None
            if olduse and newuse and moved:edge=(old[0],new[0])
            elif olduse and not newuse:edge=(old[0],p)
            elif newuse and not olduse:edge=(p,new[0])
            if edge and rank[edge[0]]<rank[edge[1]]:
                i,j=map(index.get,edge)
                examples.add((i.bit_length(),j.bit_length(),n.decode(errors='replace'),moved,b'\n' in c,old is not None and new is not None))
                affected.update(range(rank[edge[0]]+1,rank[edge[1]]+1))
        print(tag,'call-dependent violations',len(affected),len(examples),sorted(examples)[:8],flush=True)
        if tag!='021':continue
        core=max(rec['path']['units'],key=int.bit_count)
        fs=[p for p in index if index[p]&core]
        print('core',Counter((p in a,p in b) for p in fs),Counter(p.split('/')[1] for p in fs))
        induced=[(j,k,t) for j,k,t in rec['path']['edges'] if j&core and k&core]
        print('internal',len(induced),sum((Counter(t) for j,k,t in induced),Counter()))
        for causes in ['duplicate both','old new','old new duplicate','old new both','old','new']:
            rules=[(-j.bit_length(),k.bit_length()) for j,k,t in induced if set(causes.split())&t.keys()]
            G=Groups(list(index),rules)
            print('keep',causes,len(rules),sorted([m.bit_count() for m in G.units],reverse=True)[:4])
if __name__=='__main__':run(sys.argv[1:])
