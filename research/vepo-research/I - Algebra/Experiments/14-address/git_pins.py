"""Count position hints required by ordered replacement lists on one source."""
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import accumulate
from git_line_order import lines, matches, load
from pins import Edit, intervals, hit

LIMIT=2_000_000


def occurrences(text, offsets, reverse, a, i, radius):
    if a < radius or i+radius>=len(offsets):
        return (offsets[a],)
    if a==i and not radius:
        return offsets
    pattern=text[offsets[a-radius]:offsets[i+radius]]
    width=i-a+2*radius
    out=[]
    pos=text.find(pattern)
    while pos!=-1:
        k=reverse.get(pos)
        if k is not None and reverse.get(pos+len(pattern))==k+width:
            out.append(offsets[k+radius])
        pos=text.find(pattern,pos+1)
    return tuple(out)


def locate(text, new, radius, stats, budget):
    before,after=lines(text),lines(new)
    offsets=tuple(accumulate(map(len,before),initial=0))
    reverse={p:i for i,p in enumerate(offsets)}
    a=b=0
    edits=[]
    for i,j in list(matches(before,after))+[(len(before),len(after))]:
        if a!=i or b!=j:
            choices=occurrences(text,offsets,reverse,a,i,radius)
            budget-=len(choices)
            if budget<0:
                return None
            stats['occurrences']+=len(choices)
            stats['context']+=offsets[a]-offsets[max(0,a-radius)]
            stats['context']+=offsets[min(i+radius,len(before))]-offsets[i]
            edits.append(Edit(text[offsets[a]:offsets[i]],b''.join(after[b:j]),offsets[a],choices))
        a,b=i+1,j+1
    return edits


def verify(text,new,edits,pins,exact):
    options=[(e.intended,) if i in pins else e.starts for i,e in enumerate(edits)]
    lower=[]
    last=-1
    for e,choices in zip(edits,options):
        q=choices[bisect_right(choices,last)]
        lower.append(q)
        last=q+len(e.old)
    next_pos=len(text)+1
    for i in reversed(range(len(edits))):
        e=edits[i]
        choices=options[i]
        end=bisect_left(choices,next_pos-len(e.old))
        assert end>0
        next_pos=choices[end-1]
        for q in choices[bisect_left(choices,lower[i]):end]:
            if q!=e.intended:
                assert not exact
                def single(v):
                    return text[:v]+e.new+text[v+len(e.old):]
                assert single(q)==single(e.intended)
    result=[]
    last=0
    for e in edits:
        result.extend((text[last:e.intended],e.new))
        last=e.intended+len(e.old)
    assert b''.join(result)+text[last:]==new


def measure(regular,r):
    total=Counter()
    for name,versions in sorted(regular.items()):
        for (_,old),(_,new) in zip(versions,versions[1:]):
            counts=Counter()
            edits=locate(old,new,r,counts,LIMIT-total['occurrences'])
            if edits is None:
                total['skipped']+=1
                continue
            total.update(counts)
            total['cases']+=1
            total['input']+=len(old)
            total['output']+=len(new)
            total['all']+=len(edits)
            total['unique_only']+=sum(len(e.starts)>1 for e in edits)
            weights=[1]*len(edits)
            for label,exact in [('names',True),('bytes',False)]:
                spans=intervals(old,edits,exact)
                needed,pinned=hit(weights,spans)
                verify(old,new,edits,set(pinned),exact)
                total[label]+=needed
                total[label+'_cases']+=needed>0
                if exact:
                    strong=needed
                else:
                    assert needed<=strong
                    total['strict_byte_gain']+=needed<strong
    return total


if __name__=='__main__':
    _,_,regular,opaque,scan=load()
    print('input',len(regular),len(opaque),dict(scan),flush=True)
    for r in (3,1,0):
        print('context',r,dict(measure(regular,r)),flush=True)
