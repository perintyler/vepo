from streams866 import *
K=[('p',(1,),5),('q',(1,2),6),('p',(TRUE,),1)]
w=Budget()
states=[]
for x in [{1:False,2:False},{1:False,2:True},{1:True,2:True},{1:False,2:True}]:
    states.append((x,layouts(x,K,w)[0]))
r=measure(states,K,w)
assert (r['raw'],r['once'],r['writes'],r['silent'],r['peak'])==(15,13,4,1,2)
print(r)
