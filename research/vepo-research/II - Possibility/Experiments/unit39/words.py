from itertools import product
total=symbols=0
for R in (1,2):
    for mask in range(1<<R):
        f=[i+1 for i in range(R) if mask>>i&1]
        pos=R+1
        marks={}
        for d in f:
            marks[pos]='0'
            marks[pos+d]='1'
            pos+=d+R+2
        P=pos
        D=len(marks)
        pattern=[]
        for x in range(P):
            if x in marks: continue
            lo='1' if marks.get(x-1)=='1' else ''
            hi='0' if marks.get(x+1)=='0' else ''
            pattern.append((lo+'0'+hi,lo+'1'+hi))
        pads=[('0','00')]*R
        menus=pads+pattern+pads
        assert all(1<=len(a)<=2 and 1<=len(b)<=2 and a!=b for a,b in menus)
        symbols+=sum(len(a)+len(b) for a,b in menus)
        L=P+3*R
        assert total+2**len(menus)<=500000
        output=set()
        vectors=0
        for v in product(*menus):
            total+=1
            word=''.join(v)
            if len(word)==L:
                output.add(word)
                vectors+=1
        expected=(R+1)<<(P-D)
        if 1 not in f: expected-=R<<(P-1-2*D)
        if R==2 and 2 not in f:
            expected-=1<<(P-2-2*D)
            if 1 not in f: expected+=1<<(P-2-3*D)
        print(R,f,P,L,vectors,len(output),expected)
        assert len(output)==expected
print('totals',total,symbols)
