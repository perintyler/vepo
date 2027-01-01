from proof618 import *
local=Path(__file__).parent
def requests(K,rows,active,files,global_name=False):
    inverse={p:k for k,p in files.items()}
    paths=defaultdict(set)
    structs=defaultdict(list)
    records=set()
    for j,row in enumerate(rows):
        p=K[j][0]
        for t,l,h,k,names in row:
            fields=tuple(sorted(names[k:]))
            if len(set(fields))!=len(fields):continue
            if t=='S':
                structs[p,names[0]].append((fields,j))
                paths[names[0]].add(p)
            else:records.add((j,tuple(names[:k]),t,fields))
    rules={}
    stats=Counter()
    for j,path,t,fields in sorted(records):
        src=K[j][0]
        if len(path)==1:
            sym=path[0]
            dest=src,sym
            if global_name and dest not in structs and len(paths[sym])==1:
                dest=next(iter(paths[sym])),sym
        else:dest=endpoint(path,inverse[src],files)
        if dest not in structs:
            stats['unrecognized']+=1
            continue
        heads={i for decl,i in structs[dest] if (set(fields)<=set(decl) if t=='U' else fields==decl)}
        if not heads or any(a[j] and not any(a[i] for i in heads) for a in active[:2]):
            stats['unsupported']+=1
            continue
        rules[j,path,t,fields,dest]=tuple(sorted(heads))
        stats[t]+=1
    return rules,stats

def load_fields():
    inv,K,_,extra=load()
    inv.clauses+=extra
    data=(local/'fields.json').read_bytes()
    assert sha256(data).hexdigest()=='2788f921404836d1c1aff9a76467ba07384591e0a3b2a128cc945e32c28b65b0'
    rows=json.loads(data)
    chunks,active,_,files=json.loads((here/'parse.json').read_bytes())
    assert chunks==K and len(rows)==len(K)
    return inv,K,active,{tuple(k):p for k,p in files},rows

def inventory():
    inv,K,active,files,rows=load_fields()
    previous=set()
    models={}
    for row in (here.parent/'physical615/suite.log').read_text().splitlines():
        if row.startswith('ok '):
            tag=row.split()[1]
            z=int(row.split()[4],16)
            x={i:bool(z>>i&1) for i in inv.problem.a.source}
            if labels(K,x)[1601]:x[1879]=True
            models[tag]=labels(K,x)
    for wide in [False,True]:
        rules,stats=requests(K,rows,active,files,wide)
        clauses={c for r,prov in rules.items() for c in implications(K,r[0],prov)}
        fresh=sorted(clauses-set(inv.clauses))
        print('rules',wide,len(rules),len(clauses),len(fresh),len({r[0] for r in rules}),stats)
        w=Work()
        bad=refuted(inv.clauses,[tuple(-t for t in c) for c in fresh],w)
        novel=[c for c,res in zip(fresh,bad) if not res]
        print('novel',len(novel),novel[:15],dict(w))
        for name,mask in models.items():
            absent=[(r,p) for r,p in rules.items() if mask[r[0]] and not any(mask[i] for i in p)]
            print('absent',wide,name,len(absent),[(r[:3],r[4],p) for r,p in absent][:6])
        assert previous<=clauses
        previous=clauses
if __name__=='__main__':inventory()
