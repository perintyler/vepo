from normal613 import *
V,C,D,L,N=inputs()
w=Work()
Q,A=project(V,C,D,w)
cnt=Counter(t for c in Q for t in c)
for i in sorted(set(abs(t) for t in cnt if abs(t)<offset)):
    print(i,cnt[i],cnt[-i],Counter((len(c),sum(abs(t)>=offset for t in c)) for c in Q if i in c or -i in c).most_common(4))
print('high',Counter(abs(t) for c in Q for t in c).most_common(15))
print('width',len(Q),max(map(len,Q)))
