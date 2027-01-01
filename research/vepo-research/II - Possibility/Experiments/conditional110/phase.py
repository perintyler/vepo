from need import *
def facts(t):
    M=digit(57)
    free,need,pair=calculate(t,M)
    for b,v in pair.items():
        print(b.bit_length(),[(s,r) for s in (0,1) for r in (0,1) if t.d.apply(v,t.d.cube(M|b,s*M|r*b))])
    print(t.d.visits,len(t.d.nodes),len(t.d.ops))
if __name__=='__main__':facts(Groups('604'))
