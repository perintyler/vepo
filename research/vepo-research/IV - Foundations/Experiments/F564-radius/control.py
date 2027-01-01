from page_chains import pack
pages=pack((8,)*3,3).pages
forced=set()
for h in range(3):
    for a,b,side,i in ((0,1,"A",2),(0,1,"A",4),(0,2,"B",0),(1,2,"B",3)):
        if h==1 and side=="B": continue
        # Unused chains always take A0 B1.
        t={(k,s,j) for k in range(3) for s,r in zip("AB",(a,b) if h==k else (0,1))
           for j in ((0,1),(2,3,4),(5,6,7))[r]}
        def hit(t):
            return any((k,"A",x) in t and (k,"B",y) in t
                       for k in range(3) for x in range(8) for y in range(x+1))
        u=t|{(h,side,i)}
        assert not hit(t) and hit(u) and not set(pages[0]+pages[1])&u
        forced.add(next(p for p,row in enumerate(pages) if (h,side,i) in row))
print(sorted(forced))
assert len(forced)==10
