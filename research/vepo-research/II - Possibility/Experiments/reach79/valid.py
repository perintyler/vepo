from dynamic import *
import random,itertools
r=random.Random(7901)
def step(rows,choices,n):
    todo=n
    seen={}
    while todo:
        u=todo&-todo
        todo^=u
        if u in seen:continue
        result=[]
        for p,options in rows[u].items():
            bag,edges=options[choices[p]]
            todo|=edges
            result.append((p,bag))
        seen[u]=tuple(result)
    return tuple(sorted(seen.items()))
def small():
    w=Counter()
    for trial in range(500):
        ds=tuple((1<<r.randint(1,3))-1 for i in range(r.randint(1,5)))
        names=[1<<j for j in range(r.randint(1,7))]
        rows={}
        for n in names:
            parts={}
            for i,d in enumerate(ds):
                if r.random()<.6:
                    parts[i]=[]
                    for v in bits(d):
                        e=sum(j for j in names if r.random()<.15)
                        parts[i].append(((e,r.randrange(2)),e))
            rows[n]=parts
        answer=compiler(rows,ds,w)
        for n in names:
            allrows={step(rows,z,n) for z in itertools.product(*(range(d.bit_count()) for d in ds))}
            w['brute']+=math.prod(d.bit_count() for d in ds)
            assert len(allrows)==answer(n)[4]
    print('tiny',w)
    # first branch absent, second leads to two values and back to initial name
    rows={1:{0:[((),0),((1,),2)]},2:{1:[((2,),1),((3,),1)]}}
    res=compiler(rows,[3,3],Counter())(1)
    assert res[3:]==(2,3,4)
    print('cycle',res)
def stats(src):
    data=load(src)
    answers=json.loads(Path('answers.json').read_bytes())
    wrong=json.loads(Path('wrong.json').read_bytes())
    for fan,row in answers.items():
        assert all(v[:2]+v[3:]==wrong[fan][n][:2]+wrong[fan][n][3:] for n,v in row.items())
        print(fan,len(row),sum(v[2]>1 for v in row.values()),sum(v[4]>1 for v in row.values()),sum(v[4] for v in row.values()),sum(v[5] for v in row.values()),[(n,v) for n,v in row.items() if v[4]<v[5]])
    names,rows=extract(data,10000)
    # Independent iterative reachability and literal partitions on static lower/upper.
    def scan(n,may):
        todo={n}
        reached=set()
        while todo:
            u=todo.pop()
            if u in reached:continue
            reached.add(u)
            for opts in rows[u].values():
                nxt=[set(bits(e)) for _,e in opts]
                todo.update((set.union if may else set.intersection)(*nxt))
        size=1
        for p,d in enumerate(data[1]):
            if d==1:continue
            cols=[rows[u][p] for u in reached if p in rows[u]]
            size*=len({tuple(c[i][0] for c in cols) for i in range(d.bit_count())})
        return len(reached),size
    fixed=['run_cli','layer_attr','qa_queue_strict_partial_accept_and_clean_batch','qa_queue_strict_partial_accept_and_clean_land']
    for name in fixed+[n.decode() for n in r.sample(names,50)]:
        u=1<<names.index(name.encode())
        a,b,p,low,exact,high=answers['10000'][name]
        assert scan(u,False)==(a,low) and scan(u,True)==(b,high)
        for _ in range(3):
            trace=step(rows,tuple(r.randrange(d.bit_count()) for d in data[1]),u)
            assert a<=len(trace)<=b
    print('checks',54,162)
if __name__=='__main__':small();stats(Path(sys.argv[1]))
