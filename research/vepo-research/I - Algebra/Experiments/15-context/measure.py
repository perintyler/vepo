from collections import Counter
from git_line_order import load,lines,matches
from line_wire import _u,offsets
from git_pins import occurrences
from bisect import bisect_left,bisect_right


def measure(regular):
    stats=Counter()
    for versions in regular.values():
        for (_,old),(_,new) in zip(versions,versions[1:]):
            at=offsets(old)
            before,after=lines(old),lines(new)
            index={p:i for i,p in enumerate(at)}
            starts=[]
            a=b=0
            for i,j in list(matches(before,after))+[(len(before),len(after))]:
                if i!=a or j!=b:
                    starts.append((a,i))
                a,b=i+1,j+1
            stats['cases']+=1
            stats['tags']+=(len(starts)*3+7)//8
            chosen=[]
            for k,(a,i) in enumerate(starts):
                prev=at[starts[k-1][1]] if k else -1
                stop=at[starts[k+1][0]] if k+1<len(starts) else len(old)+1
                locs=occurrences(old,at,index,a,i,0)
                width=at[i]-at[a]
                p=at[a]
                stats['positions']+=len(locs)
                stats['edits']+=1
                stats['all_absolute']+=len(_u(a))
                alternatives=locs[bisect_right(locs,prev):bisect_left(locs,stop-width)]
                def hint(q,l):
                    z=q-1 if l else q+width
                    return old[z] if 0<=z<len(old) else None
                if len(alternatives)==1:
                    cost,tag,options=0,'skip',locs
                else:
                    stats['forced_absolute']+=len(_u(a))
                    cost,tag,options=len(_u(a)),'abs',(p,)
                    for l in [True,False]:
                        marker=hint(p,l)
                        if int(marker is not None)>=cost:
                            continue
                        if sum(hint(q,l)==marker for q in alternatives)==1:
                            cost=int(marker is not None)
                            tag='byte' if cost else 'boundary'
                            options=tuple(q for q in locs if hint(q,l)==marker)
                stats[tag]+=1
                stats['chosen_extra']+=cost
                chosen.append((options,p,width))
            prev=-1
            for options,p,width in chosen:
                assert options[bisect_right(options,prev)]==p
                prev=p+width
            stop=len(old)+1
            for options,p,width in reversed(chosen):
                k=bisect_left(options,stop-width)
                assert k and options[k-1]==p
                stop=p
    return stats

if __name__=='__main__':
    _,_,regular,_,_=load()
    print(dict(measure(regular)))
