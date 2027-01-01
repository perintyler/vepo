from itertools import permutations
from collections import Counter
perms=list(permutations('0123'))
C=Counter()
def valid(s):
    # A permutation beginning with a fails somewhere iff it fails at
    # the cut immediately after an a, delaying the next a maximally.
    for j in range(len(s)):
        w=s[j+1:]+s[:j+1]
        i=w.index(s[j])
        if len(w)-i-1<7:return False
        for p in perms:
            if p[0]!=s[j]:continue
            t=iter(w[i+1:])
            if not all(c in t for c in p[1:]):return False
    return True
def normal(s):
    return ''.join(str(list(dict.fromkeys(s)).index(x)) for x in s)
def gen(s,counts):
    n=len(s)
    if n>=13 and s[-1]!='0' and min(counts)>=2:
        C['tried']+=1
        if valid(s):
            C[n]+=1
            if all(s<=normal(t[j:]+t[:j]) for t in (s,s[::-1]) for j in range(n)):
                print(s)
                C['representatives']+=1
    if n==16:return
    for c,i in enumerate(counts):
        if i<4 and str(c)!=s[-1]:
            gen(s+str(c),counts[:c]+[i+1]+counts[c+1:])
        if not i:break
gen('0',[1,0,0,0])
print(C)
