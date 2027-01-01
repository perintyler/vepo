from hard import X,cost,spend,Q
menus={
 2:[('P',0,0,0,1),('P',1,0,0,1),('S',0,0,0,2),('S',0,1,1,2)],
 3:[('L',p,i,i^p,1) for p in range(2) for i in range(2)]+[('B',p,i,i,2) for p in range(2) for i in range(2)],
 4:[('D',0,0,0,1),('D',1,1,1,1)]}
for r,m in menus.items():
    spend(16*len(m))
    tab=[Q(sum(cost(x,s[:-1])*s[-1] for s in m),sum(s[-1] for s in m)) for x in X]
    assert max(tab)==[0,4,Q(10,3),Q(37,12),3][r]
    print(r,len(m),max(tab),tab.count(max(tab)))
import hard
print('units',hard.steps)
