from helper547 import *

def clauses(a,F,parsed):
    streams=dict(zip(a.atlas.paths,a.atlas.streams))
    table=defaultdict(list)
    for (p,t,r,g,b,v),names in zip(F,parsed,strict=True):
        for ns,name,kind,lo,hi in names:
            h=streams[p][t][0]
            table[p,ns,name].append((t,h,r,g,kind))
    for (p,ns,name),entries in sorted(table.items()):
        for (t,h,r,g,k),(u,j,s,i,l) in combinations(entries,2):
            if h*j>=0:continue
            assert r==s
            row={-r,-g,-i}-{-TRUE}
            if TRUE in row or any(-b in row for b in row):continue
            yield p,ns,name,t,u,k,l,tuple(sorted(row))

def main():
    a,F,C,T,W,base=instance()
    image,x,I,fixed,lost=solve(a,C,T,W)
    assert fingerprint(image)=='105f465cfc718b225eb7af3da32d990f3293ffef2757b81b1b0fae11f68bb19a'
    S=dict(zip(a.atlas.paths,a.atlas.streams))
    inputs=[S[p][t][1] for p,t,r,g,b,v in F]
    old,new=map(read_snapshot,REFS)
    w=Work()
    parsed=parse(inputs,w)
    print('chunks',len(inputs),sum(map(len,parsed)),dict(w))
    R=list(clauses(a,F,parsed))
    rows=sorted({u[-1] for u in R})
    print('rules',len(R),len(rows),sum(c in C for c in rows),Counter((k,l) for p,ns,name,t,u,k,l,c in R))
    for tag,state,y in [('old',observe(a.atlas.paths,old,Work()),None),('new',observe(a.atlas.paths,new,Work()),None),('winner',image,x)]:
        pred=Counter()
        for (p,t,r,g,b,v),names in zip(F,parsed):
            h=S[p][t][0]
            if p not in state:continue
            if h and (x[abs(g)]!=(g>0) if y else (h>0)!=(tag=='new')):continue
            pred.update((p,ns,n,k) for ns,n,k,lo,hi in names)
        actual=Counter()
        for p,names in zip(state,parse(list(state.values()),w)):
            actual.update((p,ns,n,k) for ns,n,k,lo,hi in names)
        print('compare',tag,sum(actual.values()),sum((pred-actual).values()),sum((actual-pred).values()),dict(w))
        if y:
            assert actual==pred
            missing=[]
            for p,ns,name,t,u,k,l,c in R:
                if satisfies(c,x):continue
                assert actual[p,ns,name,k]>=1+(k==l) and actual[p,ns,name,l]
                forced=all(abs(i) in fixed for i in c)
                missing.append(forced)
                if len(missing)<=10:print('collision',p,ns,name,k,l,c,forced)
            print('alarms',len(missing),sum(missing))
    print('json',json.dumps(R))
if __name__=='__main__':main()
