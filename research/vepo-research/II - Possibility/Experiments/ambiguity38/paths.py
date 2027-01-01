from pathlib import Path
from collections import defaultdict
import json,sys
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'obligations11'))
from source import fetch,pins
from line_edits import compile_family
from menus import _Words

def inputs():
    refs=(base/'search14'/'pins.txt').read_text().splitlines()
    for name,i,j,folder,directory in [('02',pins[0],pins[2],'obligations11',sys.argv[1]),('15',refs[1],refs[5],'search14',sys.argv[2]),('30',refs[3],refs[0],'search14',sys.argv[2])]:
        index=json.loads((base/folder/'sources.json').read_bytes())
        a,b=(fetch(index,directory,p) for p in (i,j))
        size=sum(map(len,a.values()))+sum(map(len,b.values()))
        assert size<=32*1024**2
        f=compile_family(a,b)
        paths=defaultdict(list)
        for path,guard,rows in f.blocks:
            if guard==0: paths[path].append([tuple(rows)])
            elif guard<0: paths[path].append([tuple(rows)])
            else: paths[path][-1].append(tuple(rows))
        yield name,size,{p:r for p,r in paths.items() if any(len(c)==2 for c in r)}

def reference(sites):
    g=_Words(50000)
    s=0
    for step in reversed(sites):
        v=[g.prepend(row,s) for row in step]
        s=g.union(*v) if len(v)>1 else v[0]
    return g.count[s],len(g.nodes)+len(g.cache)

def prefix(x,y):
    return x.startswith(y) or y.startswith(x)

def local(sites):
    pairs=[]
    weak=strong=bytes_in=0
    unresolved=[]
    for i,site in enumerate(sites):
        if len(site)==1: continue
        a,b=site
        x,y=b''.join(a),b''.join(b)
        assert x!=y
        gap=sites[i+1][0] if i+1<len(sites) and len(sites[i+1])==1 else ()
        after=i+1+int(bool(gap))
        l,r=a+gap,b+gap
        if prefix(x,y):
            weak+=1
            z=b''.join(gap)
            if after<len(sites) and prefix(x+z,y+z):
                strong+=1
                unresolved.append(len(pairs))
        pairs.append((l,r))
        bytes_in+=len(x)+len(y)+len(b''.join(gap))
    return pairs,unresolved,weak,strong,bytes_in

def square(pairs,unresolved):
    # Shared suffix DAG. At most one empty alternative in the terminal pair.
    # Row transitions carry emitted decision bits on the first record.
    nodes=[({},0)]
    def create(arcs,end=None):
        if len(nodes)>=100000: raise OverflowError('nodes')
        nodes.append((arcs,end))
        return len(nodes)-1
    def chain(word,z):
        for tok in reversed(word): z=create({tok:[(z,0)]})
        return z
    root=0
    starts=[]
    for j in reversed(range(len(pairs))):
        left,right=pairs[j]
        if j in unresolved:
            n=min(len(left),len(right))
            assert left[:n]==right[:n]
            a,b=chain(left[n:],root),chain(right[n:],root)
            starts.append((a,b,j))
        arcs=defaultdict(list)
        end=None
        for choice,word in enumerate((left,right)):
            if not word:
                assert root==0
                end=choice<<j
            else:
                z=chain(word[1:],root)
                arcs[word[0]].append((z,choice<<j))
        root=create(arcs,end)
    seen={}
    stack=[]
    for a,b,j in starts:
        if (a,b) not in seen:
            seen[a,b]=(0,1<<j)
            stack.append((a,b))
    work=0
    while stack:
        a,b=stack.pop()
        x,y=seen[a,b]
        left,u=nodes[a]
        right,v=nodes[b]
        if u is not None and v is not None: return (x|u,y|v),len(nodes),len(seen),work
        for key in left.keys() & right.keys():
            for z,i in left[key]:
                for t,j in right[key]:
                    work+=1
                    if work>500000: raise OverflowError('products')
                    if (z,t) not in seen:
                        if len(seen)>=100000: raise OverflowError('pairs')
                        seen[z,t]=(x|i,y|j)
                        stack.append((z,t))
    return None,len(nodes),len(seen),work

def check(rows,hit):
    def form(mask):
        i=0
        words=[]
        for step in rows:
            if len(step)==1: words.extend(step[0])
            else:
                words.extend(step[mask>>i&1])
                i+=1
        return b''.join(words)
    a,b=hit
    assert a!=b and form(a)==form(b)

if __name__=='__main__':
    charge=refcost=witness=0
    for tag,size,files in inputs():
        assert len(files)<=2000
        bits=multi=plain=gap=simple=hard=nodes=states=products=refs=bad=volume=0
        for path,rows in sorted(files.items()):
            pairs,unresolved,weak,strong,amount=local(rows)
            n=len(pairs)
            bits+=n
            volume+=amount
            simple+=weak
            hard+=strong
            if n>1:
                multi+=1
                plain+=not weak
                gap+=not strong
            hit=None
            if strong:
                hit,a,b,c=square(pairs,unresolved)
                nodes+=a
                states+=b
                products+=c
                charge+=b+c
                assert charge<=3000000
            count,cost=reference(rows)
            refs+=cost
            refcost+=cost
            assert refcost<=2000000
            assert (hit is None)==(count==1<<n)
            if hit:
                witness+=1
                assert witness<=50
                check(rows,hit)
                bad+=1
                print('collision',tag,path,n,hit,count)
        print(tag,'bytes',size,'sites',bits,'changed',len(files),'multi',multi,'plain',plain,'gap',gap,'bad sites',simple,hard,'suffix DAG',nodes,'pairs',states,'products',products,'reference',refs,'collisions',bad,'joined bytes',volume)
    rows=[((),(b'a\n',)),((b'a\n',),),((b'a\n',),())]
    p,u,_,_,_=local(rows)
    h,*_=square(p,u)
    check(rows,h)
    print('tiny collision',h,reference(rows))
