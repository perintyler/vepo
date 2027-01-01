"""Compile named splices to disjoint initial/final chains, conditional on order."""
from dataclasses import dataclass
from itertools import pairwise
from line_order import START as S, END as T


def chains(links):
    """Return maximal runs, or None if no distinct-token word can contain them."""
    successor=dict(links)
    tails=set(successor.values())
    if len(successor)!=len(links) or len(tails)!=len(links) or T in successor or S in tails:
        return None
    runs=[]
    for a in sorted(successor.keys()-tails):
        row=[a]
        while row[-1] in successor:
            row.append(successor[row[-1]])
        if a==S and row[-1]==T and len(row)-1!=len(links):
            return None
        runs.append(tuple(row))
    if sum(len(row)-1 for row in runs)!=len(links):
        return None
    return tuple(runs)


@dataclass(frozen=True)
class Pattern:
    before: frozenset = frozenset()
    after: frozenset = frozenset()
    values: tuple = ()

    def install(self,word):
        """Reference executor. Old token names are disjoint from reserved births."""
        links=set(pairwise([S,*word,T]))
        if not self.before <= links:
            return None
        result=dict(links-self.before | self.after)
        values=word|dict(self.values)
        out={}
        x=S
        while result[x]!=T:
            x=result[x]
            out[x]=values[x]
        return out

    def splices(self):
        """Irreducible replacements. Initial guard is the complete before set."""
        paths={row[0]:row for row in chains(self.after)}
        for old in chains(self.before):
            new=paths[old[0]]
            survive=set(old)&set(new)
            anchors=[t for t in old if t in survive]
            assert anchors==[t for t in new if t in survive]
            i=j=0
            for a,b in pairwise(anchors):
                x=old.index(b,i+1)
                y=new.index(b,j+1)
                if x>i+1 or y>j+1:
                    yield old[i:x+1],new[j+1:y]
                i,j=x,y


def single(job,hunks):
    before, removed, made, payload=set(),set(),set(),{}
    for h in hunks:
        before.update(pairwise(h.span))
        if h.lo==h.hi and not h.payload:
            continue
        for link in pairwise(h.span[h.lo-1:h.hi+1]):
            if link in removed:
                return None
            removed.add(link)
        fresh=[]
        for line in h.payload:
            token=job,len(payload)
            fresh.append(token)
            payload[token]=line
        made.update(pairwise([h.span[h.lo-1],*fresh,h.span[h.hi]]))
    if chains(before) is None:
        return None
    return Pattern(frozenset(before),frozenset((before-removed)|made),tuple(payload.items()))


def compose(left,right):
    # Fresh-name namespace checked at the outer boundary. Subexpressions
    # may refer to the births of packets that will be prepended.
    if left is None or right is None:
        return None
    required=right.before-left.after
    if required & left.before:
        return None
    initial=left.before|required
    final=(left.after-right.before)|right.after
    if chains(initial) is None or chains(final) is None:
        return None
    output_names={x for x,y in final}
    payload=tuple(sorted((t,v) for t,v in left.values+right.values if t in output_names))
    return Pattern(initial,final,payload)


def compile_jobs(jobs):
    """Positive job IDs mint (job,offset). External inputs use job ID 0."""
    assert len({j for j,_ in jobs})==len(jobs) and all(j>0 for j,_ in jobs)
    layer=[single(j,group) for j,group in jobs] or [Pattern()]
    while len(layer)>1:
        layer=[compose(a,b) for a,b in zip(layer[::2],layer[1::2])]+(layer[-1:] if len(layer)%2 else [])
    plan=layer[0]
    if plan and any(t not in (S,T) and t[0]!=0 for link in plan.before for t in link):
        return None
    return plan
