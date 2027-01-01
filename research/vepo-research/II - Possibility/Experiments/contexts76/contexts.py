from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import re,sys,hashlib,json,math
from products import _volume,bits
from line_edits import _USE,_HEAD
pat=re.compile(r'(.+?)\s+L\d+\.\.L\d+ \(bytes (\d+)\.\.(\d+)\)(?: \(doc\))?')
fn=re.compile(rb'^\s*(?:pub(?:\([^)]*\))?\s+)?(?:(?:async|unsafe|const|extern(?:\s+"[^"]*")?)\s+)*fn\s+([A-Za-z_]\w*)\b')
def inputs(d):
    keys=json.loads((d/'keys.json').read_bytes())
    symbols=json.loads((d/'symbols.json').read_bytes())
    files=defaultdict(list)
    seen=Counter()
    duplicate=set()
    for i,((cost,p,x,h),out) in enumerate(zip(keys,symbols,strict=True)):
        raw=(d/str(i)).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==h
        sts={}
        seen['empty']+=not raw
        seen['unoutlined']+=bool(raw and not out)
        last=0
        for s in out.splitlines():
            name,start,end=pat.fullmatch(s).groups()
            start,end=int(start),int(end)
            assert 0<=start<end<=len(raw)
            if start<last:seen['overlap']+=1
            last=end
            data=raw[start:end]
            m=fn.match(data)
            tag=bool(m and m[1].decode()==name)
            seen['fn' if tag else 'other']+=1
            if name in sts: duplicate.add((p,name))
            sts[name]=tag,data
        files[p].append(sts)
    seen['duplicate']=len(duplicate)
    print('inventory',seen,flush=True)
    return files,duplicate
def calls(data):
    heads={m.start(1) for m in _HEAD.finditer(data)}
    return {m[1].decode() for m in _USE.finditer(data) if m.start(1) not in heads}
def observe(files,duplicate,broad):
    owners=defaultdict(set)
    for p,vs in files.items():
        for item in vs:
            for name,(tag,data) in item.items():
                if tag:owners[name].add(p)
    links=defaultdict(set)
    stats=Counter()
    for p,vs in files.items():
        for x,item in enumerate(vs):
            for name,(tag,raw) in item.items():
                if not broad and not tag:continue
                if (p,name) in duplicate:
                    stats['duplicates']+=1
                    continue
                for target in calls(raw):
                    ps=owners.get(target,())
                    if len(ps)!=1:
                        stats['absent' if not ps else 'multiple']+=1
                        continue
                    q,=ps
                    if (q,target) in duplicate:
                        stats['target_duplicates']+=1
                        continue
                    if p==q:
                        stats['local']+=1
                        continue
                    stats['tracked']+=1
                    links[p,name,q,target].add(x)
    print('arm',broad,len(owners),len(links),stats)
    return links
def compile_links(files,links):
    counts=Counter()
    boxes=set()
    file=set()
    changed=[]
    for (p,name,q,target),active in sorted(links.items()):
        a,b=files[p],files[q]
        if len(a)<2 or len(b)<2:continue
        counts['variable']+=1
        file.add(tuple(sorted(((p,(1<<len(a))-2),(q,(1<<len(b))-2)))))
        ca=[t.get(name,(False,None))[1] for t in a]
        pb=[t[target][1] if target in t and t[target][0] else None for t in b]
        left=sum(1<<i for i in active if 0 not in active or ca[i]!=ca[0])
        right=sum(1<<i for i,y in enumerate(pb) if y!=pb[0])
        witnessed={(ca[i],pb[0]) for i in active}
        if 0 in active:witnessed.update((ca[0],v) for v in pb)
        for i in active:
            for j,y in enumerate(pb):
                counts['pairs']+=1
                assert counts['pairs']<=10000000
                assert ((ca[i],y) not in witnessed)==bool(left>>i&1 and right>>j&1)
        if left and right:
            counts['interacting']+=1
            boxes.add(tuple(sorted(((p,left),(q,right)))))
            assert len(boxes)<=10**6
            for i in bits(left):
                for j in bits(right):
                    x,y=i.bit_length()-1,j.bit_length()-1
                    if ca[0] and pb[0] and pb[y] and ca[x].splitlines()[0]==ca[0].splitlines()[0] and pb[y].splitlines()[0]==pb[0].splitlines()[0]:
                        counts['stable_header']+=1
            changed.append((p,name,q,target,left,right))
    print('interaction',counts,len(file),len(boxes),changed[:8])
    return boxes,file
def solve(domains,boxes,work):
    @lru_cache(None)
    def rec(ds):
        work['nodes']+=1
        assert work['nodes']<=150000
        if not all(ds):return 0
        for (i,a),(j,b) in boxes:
            if ds[i]&a and ds[j]&b:
                def part(x,y):
                    nxt=list(ds)
                    nxt[i]&=x
                    nxt[j]&=y
                    return rec(tuple(nxt))
                return part(~a,-1)+part(a,~b)
        return math.prod(v.bit_count() for v in ds)
    ans=rec(domains)
    costs=[[0]*v.bit_length() for v in domains]
    (cost,size,selected),=_volume(domains,boxes,costs,work)
    assert size<=ans and all(not all(selected[p]&s for p,s in box) for box in boxes)
    return ans,size,selected
if __name__=='__main__':
    d=Path(sys.argv[1])
    files,duplicate=inputs(d)
    names=sorted(p for p,v in files.items() if len(v)>1)
    ds=tuple((1<<len(files[p]))-1 for p in names)
    print('variable',[(p,len(files[p])) for p in names])
    for broad in [False,True]:
        links=observe(files,duplicate,broad)
        for kind,box in zip(['items','files'],compile_links(files,links)):
            boxes=tuple(sorted(tuple((names.index(p),s) for p,s in b) for b in box))
            work=Counter()
            ans=solve(ds,boxes,work)
            print('solution',broad,kind,ans,work,flush=True)
            (d/f'{int(broad)}{kind}.json').write_text(json.dumps([names,ds,boxes,ans]))
