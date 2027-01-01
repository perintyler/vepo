from collections import Counter
from itertools import combinations,product
from invariant_copy import pack,unpack,number,consensus,Index


def optimum(bases,t):
    # Enumerate every legal last instruction by comparing actual words.
    words=[s+t for s in bases]
    length=min(map(len,bases))
    cost=[0]
    for j in range(1,len(t)+1):
        best=10**9
        for i in range(j):
            fixed=cost[i]+1+len(number(j-i))
            best=min(best,fixed+j-i)
            for e in range(j-i,length+j):
                if all(x[e-(j-i):e]==t[i:j] for x in words):
                    best=min(best,fixed+len(number(e)))
                    break
        cost.append(best)
    return cost[-1]


def check(ss,t,c):
    z=pack(ss,t,c)
    assert len(z)==optimum(ss,t),(ss,t,z,optimum(ss,t))
    for s in ss:
        assert unpack(s,z,len(t))==t
    c.update(dict(cases=1,input=sum(map(len,ss))+len(t),decoded=len(ss)))
    assert c['cases']<=30000 and c['input']<=1000000


def small():
    source=[bytes(s) for k in range(4) for s in product(range(2),repeat=k)]
    targets=[bytes(s) for k in range(7) for s in product(range(2),repeat=k)]
    c=Counter()
    for k in (1,2):
        for ss in combinations(source,k):
            for t in targets:
                check(ss,t,c)
    for ss,t in [([b''],b'abb'),([b'a'],b'aaa'),([b'a',b'aa'],b'a'*10),
                 ([b'ab',b'xab'],b'ab'*7),([b'abcd',b'xbcd'],b'bcd'),
                 ([b'x'*126+b'abc'],b'abcabc'),([b'x'*124+b'abcd'],b'abcdabcd')]:
        check(ss,t,c)
    for size in (126,127,128,129,16382,16383,16384):
        t=b'a'*size
        f=pack([b'a'],t,c)
        assert unpack(b'a',f,size)==t
        assert len(f)==1+2*len(number(size))
        t=b'pattern'
        base=b'x'*(size-len(t))+t
        f=pack([base],t,c)
        assert unpack(base,f,len(t))==t and len(f)==2+len(number(size))
        c['input']+=size*2+8
    for wire in [b'\x02\x01',b'\0\0',b'\x01\x01\0',b'\x01\x01\x01',
                 b'\0\x81\0a',b'\0\x01',b'',b'\x01\x01'+b'\xff'*10]:
        try:
            unpack(b'',wire,1)
        except ValueError:
            c['rejected']+=1
        else:
            raise AssertionError(wire)
    print(dict(c))


if __name__=='__main__':
    small()
