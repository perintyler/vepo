from context366 import data,Work
from gate364 import units
V,C,rep,R,L=data()
w=Work()
A,G,B=[units(R,set(s),w)for s in [(-1024,-952),(-1024,952),(1024,952)]]
print(len(A),len(G),len(B),w)
print('extra',sorted(G-(A|B)))
print('cross',sorted({x for x in G if -x in A|B}))
for c in R:
    if not G.intersection(c)and any(-x in G for x in c):
        print('boundary',c,'forced outside',[[x for x in c if x in T]for T in [A,B]])

