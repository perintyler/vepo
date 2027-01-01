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
        from basis import learn_once
        from once import _emit
        from linked import linked_difference
        from itertools import combinations
        from random import Random
        p=[]
        names=[]
        for g in groups:
            if len(g)==1:p.append(g)
            else:
                p.append((len(names),*g))
                names.append(len(names))
        from support import support_bound
        from math import comb
        from linked import linked_difference
        from itertools import combinations
        C['cases']+=1
        def rename(p,m):return [(g[0]%m,*g[1:]) if len(g)==3 else g for g in p]
        def split(p):
            return [f for g in p for f in ([g] if len(g)==1 else [(g[0],g[1],()),(g[0],(),g[2])])]
        from flat import flat_suite
        def schema(p):return [(len(g[0]),) if len(g)==1 else (g[0],len(g[1]),len(g[2])) for g in p]
        def check(key,p,q):
            names={g[0] for g in p+q if len(g)==3}
            w=Counter()
            suite=flat_suite(schema(p),schema(q),work=w).settings
            ctr=stats[key]
            ctr.update(w)
            assert ctr['terms']<=3000000
            ok=all(_emit(p,s)==_emit(q,s) for s in suite)
            if key==0:
                an=[g[0] for g in p if len(g)==3]
                bn=[g[0] for g in q if len(g)==3]
                assert an==bn and len(set(an))==len(an)
                assert ok==all(_emit(p,s)==_emit(q,s) for s in [()]+[(i,) for i in an])
            else:assert ok==(linked_difference(p,q) is None)
            from refine import normal,refine,join,Transport
            def flatten(t):
                return tuple(z for g in t for arm in (g if len(g)==1 else g[1:]) for z in arm)
            a,b=schema(p),schema(q)
            T=refine(a,b)
            U=refine(b,a)
            J=join(a,b)
            ctr.update(forward=int(isinstance(T,Transport)),back=int(isinstance(U,Transport)),
                       joined=int(J is not None),mutual=int(normal(a)==normal(b)))
            if isinstance(T,Transport):
                exact=T.apply(flatten(p))==flatten(q)
                assert exact==ok
                ctr.update(pieces=len(T.pieces),converted=T.output_size,saved_calls=len(suite),matching=exact)
            if isinstance(U,Transport):
                assert (U.apply(flatten(q))==flatten(p))==ok
                ctr.update(reversepieces=len(U.pieces),reversepayload=U.size,reverseoutput=U.output_size)
                from refine import meet
                assert meet(a,b)==normal(b)
            if J is not None:
                assert (refine(a,J).apply(flatten(p))==refine(b,J).apply(flatten(q)))==ok
            elif ok:ctr['specific']+=1
            both=sum(len(g)==3 for g in p+q)
            assert len(suite)<=both+1
            ctr.update(cases=1,equal=ok,queries=len(suite),full=2**len(names),cap=1+both,
                       inspected=sum(len(_emit(p,s))+len(_emit(q,s)) for s in suite),mask_bits=len(names)*len(suite))
        from budget import fit_blob
        from ribbon import decode
        from consensus import consensus,common_payload
        from refine import normal,refine
        aplan=[(b''.join(g[0]),) if len(g)==1 else (g[0],b''.join(g[1]),b''.join(g[2])) for g in p]
        bplan=list(decode(fit_blob(aplan,len(names)).blob))
        q,b=schema(aplan),schema(bplan)
        payload=b''.join(v for g in bplan for v in (g if len(g)==1 else g[1:]))
        full=refine(b,q)
        assert bytes(full.apply(payload))==b''.join(v for g in aplan for v in (g if len(g)==1 else g[1:]))
        inverse=full.apply(tuple(range(full.size)))
        freq=Counter(inverse)
        selected={}
        cursor=0
        for g in q:
            d=g[0] if len(g)==1 else g[1]+g[2]
            for i in inverse[cursor:cursor+d]:
                if freq[i]==2:
                    assert len(g)==3
                    selected[i]=g[0]
            cursor+=d
        rank={x:j for j,x in enumerate(sorted(selected))}
        def participant(k):
            runs=[]
            offset=0
            for g in b:
                if len(g)==3:
                    offset+=g[1]+g[2]
                    runs.append(g)
                else:
                    for i in range(offset,offset+g[0]):
                        on=i in selected and (rank[i]*8//len(selected)-k)%8<4
                        runs.append((selected[i],1,1) if on else (1,))
                    offset+=g[0]
            return normal(runs)
        plans=[participant(i) for i in range(8)]
        data=[bytes(refine(b,g).apply(payload)) for g in plans]
        from protocol import protocol
        def check_protocol(schemas,words,w,agree=True):
            h=protocol(schemas)
            w.update(direct_bits=8*min(map(len,words))+len(words)-1,direct_bytes=min(map(len,words))+(len(words)+6)//8)
            w.update(cases=1,sent=sum(map(len,words)),tokens=h.classes,
                     lower=h.hub is not None,all_invalid=all(d>h.classes for d in h.sizes))
            for board in (False,True):
                ok,n,wire=h.emit(words,board=board)
                assert h.decide(wire,board=board)==ok==agree
                if board:w.update(board_bits=n,board_bytes=len(wire))
                else:w.update(sim_bits=n,sim_bytes=len(wire))
            if agree:
                wrong=list(words)
                j=next(i for i,word in enumerate(words) if word)
                wrong[j]=bytes([words[j][0]^1])+words[j][1:]
                for board in (False,True):
                    _,_,wire=h.emit(wrong,board=board)
                    assert not h.decide(wire,board=board)
                w['caught']+=1
        check_protocol(plans,data,stats[1])
        # Same number of slots per arm. Crossed cyclic support and forced
        # repetitions of the original payload force all local bits to match.
        for mode in (3,999):
            if mode==3:
                p0=[(i%3,0,1) for i in range(6)]
                p1=p0[::-1]
            else:
                p0=[(0,0,1),(1,0,1)]
                p1=p0[::-1]
            # one byte of the Git payload per stored token in a separate control
            first=bytes([payload[0]])*len(p0)
            check_protocol([p0,p1],[first,first],stats[mode])
print(C)
for i,v in stats.items():print(i,v)
