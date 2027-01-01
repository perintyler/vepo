from quotient import *
data=load(Path(sys.argv[1]))
for f in (1,10000):
    names,rows=extract(data,f)
    lo,hi=reverse(rows,Counter())
    k=len(names)//10
    C,_,_,_=partition(rows,data[1],k,Counter())
    summary(spectrum(C))
    for p,parts in zip([i for i,x in enumerate(data[1]) if x>1],C):
        for n,items in rows.items():
            if p in items and len(set(items[p]))>1 and lo[n].bit_count()<=k<hi[n].bit_count():
                print(f,data[0][p],names[n.bit_length()-1],parts,[v for v,s in items[p]],'incoming')
                for r,tab in rows.items():
                    for q,z in tab.items():
                        on=[i for i,(b,m) in enumerate(z) if m&n]
                        if on:print('by',names[r.bit_length()-1],lo[r].bit_count(),hi[r].bit_count(),data[0][q],on)
