from focused import *
from trim import Law

def pick(core,islands,t,lower,b):
    extra=sum(max(0,v) for w,x,v in islands)
    costs=[w for w,x,v in islands]
    sums=list(accumulate(costs,initial=0))
    c=Counter()
    todo={}
    for p in core:
        assert not p.groups
        k=len(p.losses)
        d=p.best+extra-t
        j=bisect_right(sums,2*d-sum(p.losses))-1
        if j>=0 and (1<<(k+j))>lower:
            todo.setdefault(k+j,[]).append((j,p))
    ans=lower
    win=None
    for size in range(max(todo,default=-1),-1,-1):
        if (1<<size)<=ans: break
        choices={}
        for j,p in todo.get(size,()):
            fixed=sum(x for w,x,v in islands[j:] if v>0)
            q=Law(p.best+extra,(),tuple(sorted(p.losses+tuple(costs[:j]))),
                  p.low|fixed,p.high|fixed|sum(x for w,x,v in islands[:j]))
            b.add(choices,q)
            if j: todo.setdefault(size-1,[]).append((j-1,p))
        row=choices.get(((),size),[])
        print('dim',size,len(todo.get(size,())),len(row))
        for p in sorted(row,key=lambda q:sum(q.losses)-2*q.best):
            val=band(p.losses,p.best-t,c)
            if val>ans or val==ans and win is None:
                ans=val
                win=(p.low,p.high)
    print('bands',c.calls,c.steps,c.packed,ans.bit_length()-1,log2(ans) if ans else None,'saved',bool(win))
    return ans,win

if __name__=='__main__':
    records=[]
    for tag,f,g,off in instances():
        profile,_=optimize(g,f,off)
        if tag!='02hunk':
            b=Budget()
            core,isolates=solve(f,g,off,b)
        for pct in (90,75,99):
            t=(profile[0][0]*pct+199)//200
            lower=prior(tag,g,t)
            try:
                if tag=='02hunk':
                    b=Focus()
                    b.price,b.slack=dual(profile,t,lower.bit_length())
                    print(tag,t,lower.bit_length(),b.price,b.slack)
                    core,isolates=focus(f,g,off,b)
                    print('core',len(core),len(isolates),b,b.dropped)
                else: print(tag,t,lower.bit_length())
                count,win=pick(core,isolates,t,lower,b)
                print('ratio',count/lower,'work',b.scans)
                records.append([tag,pct,t,count,win])
            except OverflowError as e: print('abstain',tag,pct,e,b)
    Path(sys.argv[2]).write_text(json.dumps(records)+'\n')
