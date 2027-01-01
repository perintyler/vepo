from bounds import *
def rows(a):
    late=[bysize(completion(p)) for p in profiles(8-a)]
    pairs=set()
    for i,left in enumerate(late):
        for right in late[:i+1]:
            tick("pair")
            pairs.add(tuple(tuple(sorted(x+y,reverse=True)[:len(x)]) for x,y in zip(left,right)))
    kept=[]
    # prefix dominance tested at once using packed digits with guard bits
    width=40
    def pack(row):
        return sum(v<<(i*width) for i,v in enumerate(t for r in row for t in accumulate(r)))
    high=sum(1<<(width-1+i*width) for i in range(16))
    for row in sorted(pairs,reverse=True):
        tick("front")
        z=pack(row)
        if not any(((v+high-z)&high)==high for v,_ in kept):
            kept.append((z,row))
    return [v for _,v in kept]

def score(row,weights):
    return sum(x*y for part,counts in zip(row,weights) for x,y in zip(part,counts))

if __name__=="__main__":
    for a in range(2,8):
        menu=rows(a)
        bad=[]
        for p in profiles(a):
            tick("row")
            weights=bysize(exact(p))
            f=max(score(r,weights) for r in menu)
            if f*729>12**8*602: bad.append((round(f/12**8,5),p))
        print(a,"kept",len(menu),"bad",len(bad),sorted(bad,reverse=True)[:7])
    finish()

