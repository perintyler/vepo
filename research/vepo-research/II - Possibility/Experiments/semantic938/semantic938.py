from cores933 import *
E=Path(__file__).parent

def quotient(a,b,F,initial,r):
    w=r['work']
    V=set(a)
    m=r['atoms']=len(initial)
    assert m>0
    M=Models(V,F,[a,b],w)
    buckets=[list(initial)]
    keep=r['models']=[]
    merge=r['merged']=[]
    while True:
        unresolved=[j for j,s in enumerate(buckets) if len(s)>1]
        if not unresolved:break
        j=max(unresolved,key=lambda j:len(buckets[j]))
        row=buckets[j]
        p,q=min(row[0]),min(row[1])
        w.charge('pairs',1,1024)
        for sign in [1,-1]:
            w.charge('calls',1)
            x=M.find({lit(p,a)*sign,-lit(q,a)*sign})
            if x is not None:break
        if x is None:
            merge.append((p,q))
            row[0]=row[0]|row[1]
            del row[1]
            continue
        w.charge('words',(max(V)+63)//64,200000)
        keep.append(hex(sum(1<<i for i in V if x[i])))
        new=[]
        for subset in buckets:
            left,right=[],[]
            for group in subset:
                w.charge('split',len(group))
                i=min(group)
                assert all((x[t]==a[t])==(x[i]==a[i]) for t in group)
                (left if x[i]==a[i] else right).append(group)
            new.extend(r for r in (left,right) if r)
        assert len(new)>len(buckets)
        buckets=new
    assert w['pairs']<=m-1
    blocks=sorted((sorted(z) for z, in buckets),key=lambda a:(-len(a),a))
    r['blocks']=blocks
    return blocks

def tests():
    count=0
    for family in range(256):
        good={i for i in range(8) if family>>i&1}
        models=[{j:bool(i>>(j-1)&1) for j in (1,2,3)} for i in range(8)]
        F={tuple(-lit(j,x) for j in x) for i,x in enumerate(models) if i not in good}
        for i,j in combinations(sorted(good),2):
            a,b=models[i],models[j]
            active=[k for k in a if a[k]!=b[k]]
            q=quotient(a,b,F,[{k} for k in active],dict(work=Budget()))
            for x,y in combinations(active,2):
                assert any(x in g and y in g for g in q)==all((models[t][x]==a[x])==(models[t][y]==a[y]) for t in good)
            count+=1
    print(json.dumps(dict(checked=count)))

def main():
    tests()
    for q,a,b,F,obs,_ in panels():
        r=dict(key=q['key'],both=q['both'],work=Budget())
        w=r['work']
        try:
            w.charge('live',128)
            V=set(a)
            rep=closure(F,V,w)[3]
            initial=defaultdict(set)
            for i in sorted(V):
                if a[i]!=b[i]:initial[abs(rep[i])].add(i)
            parts=sorted(initial.values(),key=lambda s:(-len(s),min(s)))
            r['old']=len(parts[0])
            blocks=quotient(a,b,F,parts,r)
            k=r['floor']=len(blocks[0])
            gates=r['gates']=[]
            for ids in blocks:
                if len(ids)<k:break
                G=gate(F,set(ids),a)
                y=Models(V,G,[a,b],w).find(set())
                if y is not None:assert valid(toggle(y,set(ids)),F)
                gates.append(dict(ids=ids,model=sorted(i for i in V if y and y[i]),impossible=y is None))
        except OverflowError as exc:r['error']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
if __name__=='__main__':main()
