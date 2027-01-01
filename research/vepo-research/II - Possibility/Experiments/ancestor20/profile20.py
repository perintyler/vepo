from census import *
n,r,e,seq=data()
m,root,reach,free=setup(n,r,seq)
print("ignored in old",sorted(free & support(r+e)), "free",len(free))
print("raw",len(support(r)),len(support(r+e)))
for method in ('single','cone'):
    calls=nodes=0
    for i in reach:
        b=Membership(m)
        b.limit-=calls
        if i in free: continue
        force=sum(1<<m.level[t] for t in reach if (i==t if method=='single' else i in reach[t]))
        try: out=b.compare(root,root,0,force)
        except Stop as ex:
            print(method,i,'stopped',ex)
            break
        calls+=b.calls
        nodes+=len(b.table)
        print(method,i,force.bit_count(),len(b.table),b.calls,b.mass[out])
    print(method,'total',nodes,calls)
