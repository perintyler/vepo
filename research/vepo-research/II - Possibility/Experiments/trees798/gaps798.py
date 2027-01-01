from itertools import combinations_with_replacement
from effect_spectrum import Budget

def main():
    w=Budget()
    choices=[]
    for n in range(1,6):
        for i in range(2**(n-1)):
            choices.append({0,n}|{k+1 for k in range(n-1) if (i>>k)&1})
    def price(a,b,c,d):
        w.charge('slot',len(a)*len(b))
        ab={i+j for i in a for j in b}
        want=ab&{d-t for t in c}
        assert want
        def row(x,y,v):
            return min(x,v)+1-max(0,v-y)
        w.charge('slot',len(want)+1)
        return (max(a)+1)*(max(b)+1)+(max(ab)+1)*(max(c)+1)+row(max(ab),max(c),d)+sum(row(max(a),max(b),t) for t in want)
    bad=strict=None
    for a,b,c in combinations_with_replacement(choices,3):
        w.charge('support',len(a)*len(b)*len(c))
        for d in sorted({i+j+k for i in a for j in b for k in c}):
            w.charge('live',1,1000000)
            p=price(a,b,c,d),price(a,c,b,d),price(b,c,a,d)
            if p[0]>min(p):
                if bad is None:bad=(sorted(a),sorted(b),sorted(c),d,p)
                w['bad']+=1
                if max(a)<max(b)<max(c):
                    if strict is None:strict=(sorted(a),sorted(b),sorted(c),d,p)
                    w['strict']+=1
    print(dict(w),bad,strict)
if __name__=='__main__':main()
