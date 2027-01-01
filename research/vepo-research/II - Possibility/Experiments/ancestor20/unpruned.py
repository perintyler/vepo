from packed import *

def dump(file,b,out,questions,active):
    live={out[i] for pair in questions for i in pair}
    for i in range(len(b.raw)-1,1,-1):
        if i in live: live.update(b[i][1:])
    idx={0:0,1:1}
    idx.update({i:j for j,i in enumerate(sorted(live-{0,1}),2)})
    print(active,len(idx),file=file)
    for i in sorted(live-{0,1}):
        k,x,y=b[i]
        print(k,idx[x],idx[y],file=file)
    for i,j in questions: print(idx[out[i]],idx[out[j]],file=file)
    return {i:idx[v] for i,v in out.items() if v in idx}

def plan(reach,free):
    reps={}
    for i in reach:
        if i in free: continue
        if any(i in reach[j] and i!=j for j in reach[i]):
            # Equal software bits have the identical membership function.
            key=('scc',tuple(sorted(reach[i])))
        else:
            key=('twin',tuple(sorted(reach[i]-{i})),tuple(j for j in reach if j!=i and i in reach[j]))
        reps.setdefault(key,[]).append(i)
    equiv={i:vs for vs in reps.values() for i in vs}
    tasks={}
    for i in equiv:
        for j in equiv:
            if i in reach[j] or j in reach[i]: continue
            a,b=equiv[i],equiv[j]
            tasks[i,j]=tuple(sorted([a[0],b[int(a==b)]]))
    return tasks

if __name__=='__main__':
    m,root,reach,free,n,r,e=saved()
    b=Packed(m)
    out=b.derive(root,reach,free,'cone')
    tasks=plan(reach,free)
    jobs=[(i,j) for i in reach if i not in free for j in reach if j>i and j not in free]
    with open(sys.argv[2],'w') as file: idx=dump(file,b,out,jobs,n-len(free))
    print('queries',len(jobs),'mapped',len(tasks))
    own={i:b.mass[v] for i,v in out.items()}
    print('size',len(b.table),b.calls,b.flushes)
    with open(sys.argv[3],'w') as file:
        json.dump([sorted(own.items()),sorted(idx.items()),jobs],file)
