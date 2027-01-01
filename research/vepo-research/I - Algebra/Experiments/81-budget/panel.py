from git_line_order import lines,matches,load
from anchors import optimum,gaps,decode
from collections import Counter
from itertools import islice

def earliest(a,b):
    # independent table for maximum length and lex-first anchor word.
    row=[()]*(len(b)+1)
    for x in reversed(a):
        new=[()]*(len(b)+1)
        for j in reversed(range(len(b))):
            new[j]=(x,)+row[j+1] if x==b[j] else min([new[j+1],row[j]],key=lambda w:(-len(w),w))
        row=new
    i=j=0
    chain=[]
    for token in row[0]:
        i=a.index(token,i)
        j=b.index(token,j)
        chain.append((i,j))
        i+=1
        j+=1
    return chain

from frame import frame_binary
from branch_map import branch_map
from itertools import product
def spell(plan,bits):
    it=iter(bits)
    return sum((g[next(it)] if len(g)>1 else g[0] for g in plan),())
ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
stats={i:Counter() for i in (1,3,999)}
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if C['cases']>=100 or C['bytes']+len(s)+len(t)>2000000:
            continue
        C['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or C['cells']+len(a)*len(b)>400000:
            continue
        C['cells']+=len(a)*len(b)
        groups=[tuple(dict.fromkeys(w+marker for w in pair)) for pair,marker in gaps(a,b,earliest(a,b))]
        from ribbon import encode,decode,render,compile_blob,_edges
        import zlib
        C['cases']+=1
        mid=len(groups)//3
        def decisions(gs,name):
            return [(name,b''.join(g[0]),b''.join(g[-1])) if len(g)>1 else (b''.join(g[0]),) for g in gs]
        def region(gs,name):
            return (name,b''.join(b''.join(g[0]) for g in gs),b''.join(b''.join(g[-1]) for g in gs))
        for kind in stats:
            parts=([groups] if kind==1 else [groups[:mid],groups[mid:2*mid],groups[2*mid:]] if kind==3 else [[g] for g in groups])
            orig=sum([decisions(gs,i) for i,gs in enumerate(parts)],[])
            plan=[region(gs,i) for i,gs in enumerate(parts)] if kind!=999 else orig
            raw=encode(plan)
            line=encode(orig)
            trimmed=[]
            d=stats[kind]
            for g in plan:
                if len(g)==1:
                    trimmed.append(g)
                else:
                    pre,x,y,suf=_edges(g[1],g[2])
                    trimmed.append((pre,))
                    if x or y:trimmed.append((g[0],x,y))
                    trimmed.append((suf,))
                    counts=Counter(y)
                    d['byte_hits']+=sum(counts[z] for z in x)
                    d['core_cells']+=len(x)*len(y)
            trim=encode(trimmed)
            w=Counter()
            try:
                from budget import fit_blob
                cap=sum(len(g)==3 for g in orig)
                q=fit_blob(plan,cap,max_matches=min(2000000,10000000-C['matches']),max_points=min(2000000,5000000-C['points']),work=w)
                assert q is not None and q.reads<=cap
                best=q.blob
                d['entries']+=len(q.frontier)
                d['saved_reads']+=cap-q.reads
            except OverflowError:
                C['points']+=w['layer_points']
                C['matches']+=w['matches']
                d['abstain']+=1
                continue
            C['matches']+=w['matches']
            C['points']+=w['layer_points']
            d.update(w)
            assert len(best)<=min(len(raw),len(line),len(trim))
            names=[g[0] for g in plan if len(g)==3]
            order=[g[0] for g in decode(best) if len(g)==3]
            assert sorted(order)==order and set(order)<=set(names)
            assert render(best,())==s and render(best,names)==t
            settings=([set(names[i] for i in range(len(names)) if m>>i&1) for m in range(1<<len(names))]
                      if len(names)<=9 else [set(),set(names)]+[{i} for i in names])
            for bits in settings:
                assert render(best,bits)==render(raw,bits)==render(line,bits)==render(trim,bits)
            d.update(cases=1,raw=len(raw),line=len(line),trim=len(trim),best=len(best),
                     raw_zlib=len(zlib.compress(raw)),line_zlib=len(zlib.compress(line)),
                     best_zlib=len(zlib.compress(best)),raw_reads=len(names),line_reads=sum(len(g)==3 for g in orig),
                     reads=len(order),raw_wins=len(best)<len(raw),line_wins=len(best)<len(line),
                     trim_wins=len(best)<len(trim),checks=len(settings),assignments=1<<len(names))
print(C,zlib.ZLIB_RUNTIME_VERSION)
for k,v in stats.items():print(k,v)
