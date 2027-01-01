from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import math,json,sys
sys.path.append(str(Path(__file__).resolve().parent.parent/'nested77'))
from model import load,bits
def extract(data,fan):
    paths,ds,obs,defs=data
    names=sorted(t for t in defs if len(defs[t])<=fan and (fan!=1 or all(len(v)<=1 for a in defs[t].values() for v in a)))
    ids={t:1<<i for i,t in enumerate(names)}
    called=defaultdict(int)
    for (p,name,body,t,k),mask in obs.items():
        if name not in ids or t not in ids:continue
        called[p,name,body]|=ids[t]
        assert mask==sum(1<<i for i,b in enumerate(defs[name][p]) if body in b)
    rows={}
    for name in names:
        parts={}
        for p,bags in defs[name].items():
            items=[]
            for bag in bags:
                succ=0
                for body in bag:succ|=called[p,name,body]
                items.append((tuple(bag),succ))
            parts[p]=items
        rows[ids[name]]=parts
    return names,rows
def charge(w,k,n=1):
    w[k]+=n
    if w[k]>50000000:raise OverflowError(k)
def closure(graph,w):
    rev={u:0 for u in graph}
    for u,vs in graph.items():
        for v in bits(vs):rev[v]|=u
    seen=0
    order=[]
    for u in graph:
        if seen&u:continue
        stack=[u]
        while stack:
            q=stack.pop()
            if q<0:order.append(-q)
            elif not seen&q:
                seen|=q
                stack.append(-q)
                stack.extend(bits(graph[q]&~seen))
    seen=0
    groups=[]
    for u in reversed(order):
        if seen&u:continue
        todo=u
        group=0
        while todo:
            x=todo&-todo
            seen|=x
            group|=x
            todo=(todo|rev[x])&~seen
        groups.append(group)
    out={}
    for group in reversed(groups):
        reach=group
        for v in bits(group):
            for x in bits(graph[v]&~group):reach|=out[x]
        for v in bits(group):out[v]=reach
    charge(w,'graph',len(graph)+sum(x.bit_count() for x in graph.values()))
    return out
def compiler(rows,ds,w):
    must={}
    may={}
    variable={}
    varying=0
    noisy=0
    incidence={}
    for n,parts in rows.items():
        a=b=paths=0
        for p,options in parts.items():
            lo=options[0][1]
            hi=0
            for bag,x in options:lo&=x;hi|=x
            a|=lo
            b|=hi
            paths|=1<<p
            if len(set(options))>1:
                varying|=n
                variable.setdefault(n,{})[p]=options
        must[n],may[n],incidence[n]=a,b,paths
        if a!=b:noisy|=n
    static=closure(must,w)
    upper=closure(may,w)
    var=tuple(i for i,d in enumerate(ds) if d>1)
    pos={p:j for j,p in enumerate(var)}
    initial=tuple(ds[p] for p in var)
    @lru_cache(1024)
    def outgoing(name,dom):
        a,b=must[name],must[name]
        for p,options in variable[name].items():
            lo,hi=may[name],0
            for bit in bits(dom[pos[p]]):
                x=options[bit.bit_length()-1][1]
                lo&=x
                hi|=x
            a|=lo
            b|=hi
            charge(w,'out',len(options))
        return a,b
    def flood(start,dom,mode):
        reach=start
        done=0
        while more:=reach&noisy&~done:
            n=more&-more
            done|=n
            for z in bits(outgoing(n,dom)[mode]&~reach):
                charge(w,'edges')
                reach|=static[z]
        return reach
    @lru_cache(2048)
    def volume(mask,dom):
        z=1
        columns=defaultdict(list)
        for n in bits(mask):
            for p,v in variable[n].items():columns[p].append(v)
        for p,cols in columns.items():
            charge(w,'cells',len(cols)*len(cols[0]))
            z*=len({tuple(col[b.bit_length()-1][0] for col in cols) for b in bits(dom[pos[p]])})
        return z
    @lru_cache(8192)
    def count(reach,dom):
        w['states']+=1
        assert w['states']<=200000
        a=flood(reach,dom,0)
        b=flood(a,dom,1)
        low=volume(a&varying,dom)
        high=volume(b&varying,dom)
        if low==high:
            w['exact']+=1
            return low
        candidates=[]
        for n in bits(a&noisy):
            miss=outgoing(n,dom)[1]&~a
            if not miss:continue
            for p,options in variable[n].items():
                i=pos[p]
                groups=defaultdict(int)
                for x in bits(dom[i]):groups[options[x.bit_length()-1][1]&miss]|=x
                if len(groups)>1:candidates.append((len(groups),i,tuple(groups.values())))
        _,i,parts=min(candidates)
        ans=sum(count(a,dom[:i]+(z,)+dom[i+1:]) for z in parts)
        assert low<=ans<=high
        return ans
    def answer(n):
        paths=0
        for q in bits(upper[n]):paths|=incidence[q]
        p=math.prod(ds[i].bit_count() for i in var if paths>>i&1)
        low=volume(static[n]&varying,initial)
        high=volume(upper[n]&varying,initial)
        exact=count(static[n],initial)
        assert low<=exact<=high<=p<=math.prod(d.bit_count() for d in initial)
        return static[n].bit_count(),upper[n].bit_count(),p,low,exact,high
    return answer
def run(src,dest):
    data=load(src)
    allrows={}
    for fan in (1,2,4,8,16,10000):
        names,rows=extract(data,fan)
        w=Counter()
        solve=compiler(rows,data[1],w)
        assert len(rows)<=5000
        try:result={n.decode():solve(1<<i) for i,n in enumerate(names)}
        finally:print('work',fan,len(names),w,flush=True)
        allrows[fan]=result
        print('max',fan,max((v[4],n,v) for n,v in result.items()),'exact lower upper',sum(v[3]==v[5] for v in result.values()),'loose',sum(v[4]<v[5] for v in result.values()),'cli',result.get('run_cli'),flush=True)
    dest.write_text(json.dumps(allrows))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
