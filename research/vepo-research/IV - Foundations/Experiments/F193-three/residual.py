from solve import E,one,forced,put,code,canon,Counter,product,cache
import solve
steps=0
@cache
def row(x,h):
    global steps
    steps+=1
    assert steps+solve.steps<1140000
    return min((tuple(x[i] for i in p),tuple(tuple(cell[i] for i in p) for cell in h)) for p in code)
def ok(x,H,r):
    if not H:return True
    rows=[]
    for j,z in enumerate(x):
        cells=tuple(h[j] for h in H)
        if len(set(cells))==1:
            r-=one(z,cells[0])
        else:
            rows.append(row(z,cells))
    if not rows:return r>=0
    return search(tuple(sorted(rows)),r)
@cache
def search(rows,r):
    global steps
    steps+=1
    assert steps+solve.steps<1140000
    x,cells=zip(*rows)
    H=tuple(zip(*cells))
    if any(sum(one(z,c) for z,c in zip(x,h))>r for h in H):return False
    if all(map(forced,x)):return True
    choices=[]
    for j,z in enumerate(x):
        for i,a in enumerate(z):
            if a!=-1:continue
            children=[]
            valid=True
            for v in (0,1):
                sub=tuple(dict.fromkeys(put(h,j,put(h[j],i,-1)) for h in H if h[j][i] in (-1,v)))
                nx=put(x,j,put(z,i,v))
                if any(sum(one(w,c) for w,c in zip(nx,h))>=r for h in sub):
                    valid=False
                    break
                children.append((nx,sub,r-1))
            if valid:choices.append(sorted(children,key=lambda c:-len(c[1])))
    return any(all(ok(*p) for p in paths) for paths in sorted(choices,key=lambda z:sum(len(p[1]) for p in z)))

def trial():
    stats=Counter()
    for z in (0,1,2):
        for idx in product(range(4),repeat=4):
            if not canon(idx):continue
            for sign in product(range(2),repeat=3):
                values=(0,)+sign
                if all(values[j]==values[k] or idx[j]!=idx[k] for j in range(4) for k in range(j)):
                    stats['full prefix']+=1
                    continue
                for m in (0,1):
                    H=tuple((put(E,0,j//2),put(E,0 if j<2 else z,j%2),put(E,idx[j],m^values[j])) for j in range(4))
                    if not ok((E,)*3,H,9):
                        stats['reject '+str(m)]+=1
                        break
                else:
                    print('success',z,idx,values,steps+solve.steps,flush=True)
                    stats['pass']+=1
        print('progress',z,stats,steps+solve.steps,flush=True)
if __name__=='__main__':trial()
