from opt619 import *
from collections import deque
home=Path(__file__).parent
def target(path,src,inverse,files):
    if len(path)==1:return src,path[0]
    dest=endpoint(path,inverse[src],files)
    if dest:return dest
    if path[0] not in ('crate','super','self'):
        dest=files.get(inverse[src]+tuple(path[:-1]))
        if dest:return dest,path[-1]

def graph(K,rows,fields,calls,files):
    inv={p:k for k,p in files.items()}
    links=set()
    seeds=set()
    wants=set()
    for j,(p,*_) in enumerate(K):
        for t,l,h,k,parts in rows[j]:
            if t=='D':
                seeds.add((j,p,parts[0],('N',)))
                continue
            path=tuple(parts[:k])
            if path[-1]=='self' and k>1:path=path[:-1]
            ref=target(path,p,inv,files)
            if not ref:continue
            q,sym=ref
            name=parts[-1] if t=='R' else sym
            if sym!='*':wants.add((j,q,sym,('N',)))
            if name!='_':links.add((j,p,name,q,sym))
        for t,l,h,k,parts in fields[j]:
            shape=tuple(sorted(parts[k:]))
            if len(shape)>len(set(shape)):continue
            if t=='S':seeds.add((j,p,parts[0],('S',shape)))
            else:
                ref=target(tuple(parts[:k]),p,inv,files)
                if ref:wants.add((j,*ref,(t,shape)))
        for t,path,n in calls[j]:
            if t=='D':seeds.add((j,p,path[0],('F',n)))
            else:
                ref=target(tuple(path),p,inv,files)
                if ref:wants.add((j,*ref,('F',n)))
    return sorted(seeds),sorted(links),sorted(wants)
def insert(S,a,w):
    w.charge('subset',len(S))
    if any(x<=a for x in S):return False
    S.difference_update([x for x in S if a<x])
    S.add(a)
    return True

def provenance(seeds,links,w):
    source=defaultdict(list)
    for j,p,name,q,sym in links:source[q,sym].append((j,p,name))
    data=defaultdict(set)
    queue=deque()
    def emit(p,sym,key,proof):
        if insert(data[p,sym,key],proof,w):
            w.charge('proof',1,200000)
            w.charge('support',len(proof),2000000)
            queue.append((p,sym,key,proof))
    for j,p,sym,key in seeds:emit(p,sym,key,frozenset([j]))
    while queue:
        p,sym,key,proof=queue.popleft()
        if proof not in data[p,sym,key]:continue
        for j,q,name in source.get((p,sym),[])+source.get((p,'*'),[]):
            w.charge('steps',1)
            emit(q,sym if name=='*' else name,key,proof|{j})
    grouped=defaultdict(dict)
    for (p,sym,key),S in data.items():grouped[p,sym][key]=S
    return grouped
def matches(key,want):
    if want[0]=='E':return key==('S',want[1])
    if want[0]=='U':return key[0]=='S' and set(want[1])<=set(key[1])
    return key==want
def select(data,wants,active,w):
    stats=Counter()
    laws={}
    for j,p,sym,want in wants:
        S=set()
        for key,proofs in data.get((p,sym),{}).items():
            if matches(key,want):
                for a in sorted(proofs,key=sorted):insert(S,a,w)
        if not S:
            stats['absent',want[0]]+=1
            continue
        if any(t[j] and not any(all(t[i] for i in a) for a in S) for t in active[:2]):
            stats['unsupported',want[0]]+=1
            continue
        stats['law',want[0]]+=1
        laws[j,p,sym,want]=sorted(tuple(sorted(a)) for a in S)
    return laws,stats
def clauses(K,laws,w):
    out=set()
    for (j,*_),S in laws.items():
        cover={frozenset(-t for t in K[j][2:4]) - {-TRUE}}
        for support in S:
            need={t for i in support for t in K[i][2:4]}-{TRUE}
            tmp=set()
            for a in sorted(cover,key=sorted):
                for t in sorted(need):
                    if -t not in a:
                        insert(tmp,a|{t},w)
                        w.charge('dist',1,400000)
            cover=tmp
        out.update(tuple(sorted(a)) for a in cover)
        assert len(out)<400000
    return out
def inputs():
    inv,K,active,files,fields=load_fields()
    payload=(home/'imports.json').read_bytes()
    assert sha256(payload).hexdigest()=='3a99753f6d32d36293ec8678bafca8edbca7242205e0adeb0286bdbc98ed351c'
    rows=json.loads(payload)
    calls=json.loads((here/'parse.json').read_bytes())[2]
    return K,active,files,rows,fields,calls

def contract(verbose=False):
    inv,K,active,direct=problem(False)
    chunks,_,files,rows,fields,calls=inputs()
    assert K==chunks
    w=Work()
    graphdata=graph(K,rows,fields,calls,files)
    seeds,links,wants=graphdata
    data=provenance(seeds,links,w)
    laws,stats=select(data,wants,active,w)
    fresh=sorted(clauses(K,laws,w)-set(inv.clauses))
    if verbose:
        print('graph',len(seeds),len(links),len(wants),len(data),len(laws),stats)
        print('terms',Counter(map(len,laws.values())),Counter(len(t) for S in laws.values() for t in S))
        print('focus',[(r,S) for r,S in laws.items() if r[2]=='ComputePlan' and (r[0]==1242 or r[3]==('N',))][:8])
        print('new',len(fresh),Counter(map(len,fresh)),sum(refuted(inv.clauses,[tuple(-t for t in c) for c in fresh],w)),dict(w))
        models={'mixed':active[2]}
        for tag,log,key in [('direct','opt.log','False mixed'),('wide','split.log','1135 False')]:
            z=int(next(row.split()[-1] for row in (local/log).read_text().splitlines() if row.startswith('model '+key+' ')),16)
            models[tag]=labels(K,{i:bool(z>>i&1) for i in inv.problem.a.source})
        for label,mask in models.items():
            fails=[r for r,S in laws.items() if mask[r[0]] and not any(all(mask[i] for i in t) for t in S)]
            print('fail',label,len(fails),Counter(r[3][0] for r in fails),[r for r in fails if r[2]=='ComputePlan'][:3])
    inv.clauses+=fresh
    return inv,K,active,laws,graphdata
if __name__=='__main__':contract(True)
