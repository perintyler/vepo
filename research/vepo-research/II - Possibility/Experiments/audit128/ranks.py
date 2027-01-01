from fixed import *
def ranks(f,L,X):
    w=Limited()
    d=Fast(w)
    u=setup2(d,f,L,X)
    n=X.bit_count()
    # Enumerate in base 2**(n+1), coefficients cannot carry.
    q=1<<(n+1)
    @cache
    def visit(t):
        if t<2:return 1-t
        j,l,h=d.nodes[t]
        s=d.support[t].bit_count()-1
        def extend(a):
            return visit(a)*(q+1)**(s-d.support[a].bit_count())
        return extend(h)+q*extend(l)
    a=visit(u)*(q+1)**(n-d.support[u].bit_count())
    print('diagram',w,flush=True)
    return [(a//q**i)%q for i in range(n+1)]
