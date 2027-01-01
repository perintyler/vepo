"""Construct order constraints using only versions of live adjacent pairs."""
from collections import Counter
from itertools import product
from interval import reach
from trace import load, reconstruct, prepare, serial, metrics, check

LEFT,RIGHT=-1,-2

def links(row,lo,hi):
    for k in range(lo,hi+1):
        yield row[k-1] if k else LEFT, row[k] if k<len(row) else RIGHT


def tracker(versions,events,radius,edges,stats):
    assert radius>=1
    start=versions[0][0]
    edges.update((start,j) for j,_ in versions[1:])
    current={}
    for j,old,new,edits in events:
        if j==start:
            current={pair:(j,set()) for pair in links(new,0,len(new))}
            stats['births']+=len(current)
            continue
        for a,i,b,k in edits:
            lo=max(a-radius+1,0)
            hi=min(i+radius-1,len(old))
            for pair in links(old,lo,hi):
                writer,readers=current[pair]
                edges.add((writer,j))
                readers.add(j)
                stats['reads']+=1
        for a,i,b,k in edits:
            for pair in links(old,a,i):
                writer,readers=current.pop(pair)
                edges.update((r,j) for r in readers if r!=j)
                stats['deaths']+=1
        for a,i,b,k in edits:
            for pair in links(new,b,k):
                assert pair not in current
                current[pair]=(j,set())
                stats['births']+=1
        assert set(current)==set(links(new,0,len(new)))


def events(versions):
    from trace import lines,matches
    row, before, fresh = [], [], 0
    for j,data in versions:
        after=lines(data)
        edits=[]
        a=b=0
        new=[]
        for i,k in list(matches(before,after))+[(len(before),len(after))]:
            if i!=a or k!=b:
                edits.append((a,i,b,k))
                new.extend(range(fresh,fresh+k-b))
                fresh+=k-b
            if i<len(before):
                new.append(row[i])
            a,b=i+1,k+1
        yield j,row,new,edits
        row,before=new,after


def tiny():
    strings=[b'']+[b''.join(v) for k in (1,2) for v in product([b'a\n',b'b\n'],repeat=k)]
    trials=0
    for rows in product(strings,repeat=4):
        versions=list(enumerate(rows))
        for radius in (1,3):
            live=set()
            tracker(versions,events(versions),radius,live,Counter())
            for side in ('left','right'):
                tape=set()
                prepare(versions,side,radius,tape,Counter())
                assert reach(4,live)==reach(4,tape),(versions,radius,side,live,tape)
                trials+=1
    print('small paired comparisons',trials,flush=True)


def main():
    n,paths,regular,opaque=load()
    for r in (1,3):
        edges=serial(opaque)
        stats=Counter()
        for versions in regular.values():
            tracker(versions,events(versions),r,edges,stats)
        actual,rank=metrics(n,edges)
        print('radius',r,'adjacency',dict(stats),flush=True)
        for side in ('left','right'):
            comparison=serial(opaque)
            traces=Counter()
            for v in regular.values():
                data=prepare(v,side,r,comparison,traces)
                check(data,v,rank,False)
            assert actual==reach(n,comparison)
            print(side,'equal closure and valid reverse-priority order',len(actual),flush=True)

if __name__=='__main__':
    tiny()
    main()
