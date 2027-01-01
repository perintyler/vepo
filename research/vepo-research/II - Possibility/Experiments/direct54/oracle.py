import sys,json,re,math,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from bisect import bisect_left
from itertools import combinations
from difflib import SequenceMatcher
from functools import cache
base=Path(__file__).resolve().parent.parent
def load(p):
    return json.loads((base/p).read_bytes())

def rows(buf):
    return re.findall(rb'[^\n]*\n|[^\n]+\Z',buf)

def snapshots(root):
    idx=load('obligations11/sources.json')
    for key in ['6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b','d6036f206787580a4b0f6d8548b43e1579589ecf','20e95f5c848fc0a6a76b78eba51c3ac53ff69f94']:
        data={}
        for p,h in idx[key].items():
            data[p]=(Path(root)/h).read_bytes()
            assert hashlib.sha256(data[p]).hexdigest()==h
        yield data

def audit():
    seen={}
    for folder in ['native50','relative51','freeze53']:
        ids={p:(n,s,i,d) for n,s,i,d,p in load(folder+'/files.json')}
        results=defaultdict(dict)
        fixture=(base/folder/'native.log').read_text().split('fixture ')[1].split()[0]
        for line in (base/folder/'receipts.jsonl').read_text().splitlines():
            arm,req,data=json.loads(line)
            result,=json.loads(data)['report']['results']
            assert req['deltas']==[fixture]==[result['delta_id']]
            assert result['status'] in ('clean','parse_error')
            for p,r in zip(req['paths'],result['files'],strict=True):
                assert r['path']==p and r['language']=='Rust' and not r['executable']
                assert p not in results[arm]
                results[arm][p]=(r['issue'] is not None,r['digest'])
        assert results['eager']==results['verify'] and set(ids)==set(results['verify'])
        for p,(name,s,k,h) in ids.items():
            if name!='021': continue
            label=(h,*results['eager'][p])
            assert seen.setdefault((s,k),label)==label
    return seen

def menus(a,b,seen,extended):
    anchor=int(next(x for x in (base/'native50/result.txt').read_text().splitlines() if x.startswith('winner 021 ')).split()[2],16)
    offset=0
    allmenus={}
    for path in sorted(a.keys()|b.keys()):
        u,v=rows(a.get(path,b'')),rows(b.get(path,b''))
        if u==v:
            allmenus[path]=[b''.join(u)]
            continue
        blocks=[]
        mask=0
        i=j=0
        for m in SequenceMatcher(None,u,v).get_matching_blocks():
            if i!=m.a or j!=m.b:
                bit=1<<offset
                mask|=bit
                blocks.append((bit,b''.join(u[i:m.a]),b''.join(v[j:m.b])))
                offset+=1
            blocks.append((0,b''.join(u[m.a:m.a+m.size]),b''))
            i=m.a+m.size
            j=m.b+m.size
        def build(k):
            return b''.join(new if bit&k else old for bit,old,new in blocks)
        assert build(0)==a.get(path,b'') and build(mask)==b.get(path,b'')
        frozen=seen[path,anchor&mask][1]
        words=set()
        for (p,k),(fingerprint,flag,digest) in seen.items():
            if p!=path: continue
            assert k&~mask==0
            raw=build(k)
            assert hashlib.sha256(raw).hexdigest()==fingerprint
            if frozen:
                if k!=anchor&mask: continue
            elif flag or not extended and k not in [0,mask] and (path,k) not in primary: continue
            assert raw not in words
            words.add(raw)
        assert build(anchor&mask) in words
        allmenus[path]=sorted(words)
    assert offset==1390
    return allmenus

def distances(x,y,stats):
    lo=0
    while lo<min(len(x),len(y)) and x[lo]==y[lo]: lo+=1
    i,j=len(x),len(y)
    while i>lo and j>lo and x[i-1]==y[j-1]: i-=1; j-=1
    x,y=x[lo:i],y[lo:j]
    matches=defaultdict(list)
    for k,c in enumerate(y): matches[c].append(k)
    visits=sum(len(matches.get(c,())) for c in x)
    if stats['hunt']+visits<=20000000:
        tails=[]
        for c in x:
            for k in reversed(matches.get(c,())):
                z=bisect_left(tails,k)
                if z==len(tails): tails.append(k)
                else: tails[z]=k
        stats['hunt']+=visits
        length=len(tails)
    else:
        stats['fallback']+=1
        stats['blocks']+=len(x)*((len(y)+63)//64)
        assert stats['blocks']<=200000000
        masks={c:sum(1<<i for i in indices) for c,indices in matches.items()}
        gaps=-1
        for c in x:
            mark=gaps&masks.get(c,0)
            gaps=(gaps+mark)|(gaps-mark)
        length=(~gaps).bit_count()
    return len(x)+len(y)-2*length

def extract(path,buf):
    for row in rows(buf):
        starts=set()
        for token in re.finditer(rb'\bfn[ \t]+([A-Za-z_]\w*)[ \t]*\(',row):
            starts.add(token.start(1))
            yield True,(token[1],path,row)
        for token in re.finditer(rb'\b([A-Za-z_]\w*)[ \t]*\(',row):
            if token.start(1) not in starts:
                yield False,(token[1],path,row)

def boxes(a,b,menus,stats):
    def endpoints(data):
        definitions=defaultdict(list)
        uses=set()
        for p,d in data.items():
            for isdef,key in extract(p,d):
                if isdef: definitions[key[0]].append(key)
                else: uses.add(key)
        return definitions,uses
    left,right=endpoints(a),endpoints(b)
    names={n for n in set(left[0])|set(right[0]) if max(len(left[0][n]),len(right[0][n]))==1}
    allowed={}
    for use in left[1]|right[1]:
        n=use[0]
        if n not in names: continue
        need=[defns[n] for defns,uses in [left,right] if use in uses]
        if all(need): allowed[use]=set().union(*need)
    defined=defaultdict(int)
    anydef=defaultdict(lambda:defaultdict(int))
    used=defaultdict(int)
    out=set()
    domains={p:(1<<len(words))-1 for p,words in menus.items()}
    def forbid(pred):
        d={}
        for p,mask in pred: d[p]=d.get(p,domains[p])&mask
        if all(d.values()):
            out.add(tuple(sorted((p,s) for p,s in d.items() if s!=domains[p])))
            assert len(out)<=100000
    for p,words in menus.items():
        for k,word in enumerate(words):
            bit=1<<k
            here=set()
            for decl,key in extract(p,word):
                stats['records']+=1
                assert stats['records']<=1000000
                name=key[0]
                if decl and name in names:
                    if name in here: forbid([(p,bit)])
                    here.add(name)
                    defined[key]|=bit
                    anydef[name][p]|=bit
                elif not decl and key in allowed: used[key]|=bit
    for defs in anydef.values():
        for two in combinations(defs.items(),2): forbid(two)
    for use,mask in used.items():
        forbid([(use[1],mask)]+[(site[1],~defined[site]) for site in allowed[use]])
    stats.update({'arity'+str(k):v for k,v in Counter(map(len,out)).items()})
    return domains,tuple(sorted(out))

def count(dom,boxes,costs,stats):
    width=math.prod(m.bit_count() for m in dom.values()).bit_length()
    assert 2*33*width<=15000
    clamp=(1<<(33*width))-1
    def combine(x,y):
        if x is None or y is None: return None
        a,b,c=x
        u,v,w=y
        return a*u,b+v,c*w&clamp
    def sumterms(items):
        valid=[t for t in items if t]
        if not valid: return None
        best=min(x[1] for x in valid)
        value=sum(code<<((s-best)*width) for _,s,code in valid if s-best<=32)
        return sum(a for a,_,_ in valid),best,value&clamp
    @cache
    def solve(items,clauses):
        stats['states']+=1
        assert stats['states']<=100000
        d=dict(items)
        while True:
            changed=False
            left=set()
            for box in clauses:
                stats['visits']+=len(box)
                assert stats['visits']<=5000000
                if any(not s&d[p] for p,s in box): continue
                rest=tuple((p,s&d[p]) for p,s in box if d[p]&~s)
                if not rest: return None
                if len(rest)==1:
                    p,s=rest[0]
                    d[p]&=~s
                    changed=True
                else: left.add(rest)
            clauses=tuple(sorted(left))
            if not changed: break
        result=(1,0,1)
        support=Counter(p for b in clauses for p,_ in b)
        for p in list(d):
            if p not in support:
                options=d.pop(p)
                result=combine(result,sumterms([(1,w,1) for i,w in enumerate(costs[p]) if options&(1<<i)]))
        if not d: return result
        edges=defaultdict(set)
        for box in clauses:
            for p,s in box:
                edges[p].update(q for q,_ in box)
        remain=set(d)
        comps=[]
        while remain:
            todo=[min(remain)]
            group=set()
            while todo:
                p=todo.pop()
                if p not in remain: continue
                remain.remove(p)
                group.add(p)
                todo.extend(edges[p]&remain)
            comps.append(group)
        if len(comps)>1:
            for group in comps:
                part=solve(tuple((p,d[p]) for p in sorted(group)),tuple(b for b in clauses if b[0][0] in group))
                result=combine(result,part)
            return result
        stats['branches']+=1
        p=min(d,key=lambda u:(-support[u],d[u].bit_count(),u))
        options=d[p]
        parts=[]
        while options:
            bit=options&-options
            options-=bit
            d[p]=bit
            parts.append(solve(tuple(sorted(d.items())),clauses))
        return combine(result,sumterms(parts))
    got=solve(tuple(sorted(dom.items())),boxes)
    stats['hits']=solve.cache_info().hits
    solve.cache_clear()
    if not got: return None
    n,m,p=got
    return n,m,[(p>>(k*width))&((1<<width)-1) for k in range(33)]

def real():
    global primary
    primary={(p,x) for n,p,x,h in load('native50/keys.json') if n=='021'}
    a,b,t=snapshots(sys.argv[1])
    seen=audit()
    previous=(base/'freeze53/initial.txt').read_text().splitlines()
    import ast
    totals=[int(x.split()[1]) for x in previous if x.startswith('count ')]
    levels=[ast.literal_eval(x[5:]) for x in previous if x.startswith('near ')]
    for extended in (False,True):
        stats=Counter()
        pool=menus(a,b,seen,extended)
        for p in t: pool.setdefault(p,[b''])
        costs={}
        for p,words in pool.items():
            ref=rows(t.get(p,b''))
            stats['lines']+=len(ref)
            costs[p]=[]
            for w in words:
                src=rows(w)
                stats.update(words=1,bytes=len(w),lines=len(src))
                assert stats['words']<=600 and stats['bytes']<=24*1024**2 and stats['lines']<=2000000
                costs[p].append(distances(src,ref,stats))
        domains,conditions=boxes(a,b,pool,stats)
        ans=count(domains,conditions,costs,stats)
        print(extended,stats,ans,flush=True)
        n,m,coeff=ans
        assert n==totals[extended] and m==12243
        assert levels[extended]==[(j,sum(coeff[:j+1])) for j in range(33)]
if __name__=='__main__': real()
