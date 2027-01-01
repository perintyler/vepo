from exchange786 import *
name=sys.argv[1]
args=data(name)
z=EffectSpectrum(*args,delay=int(sys.argv[2]))
d=max(z.counts,key=z.counts.get)
layer=Layer(z,d,[b for _,_,b in args[-1]])
lines=(Path(__file__).parent.parent/'rounded785'/(name+'.log')).read_text().splitlines()
assert int(lines[0].split()[3])==layer.total
r=ast.literal_eval(next(l for l in lines if l.startswith('curve ')).split(' ',2)[-1])
lo,hi=max(zip(r,r[1:]),key=lambda t:t[1][0]-t[0][0])
a,b=hi[0]-lo[0],lo[1]-hi[1]
assert a==7112
out=[]
for sign,q in [(1,lo),(-1,hi)]:
    gc.collect()
    w=Budget()
    try:pt,m,t,x,free,k=face(layer,a,b,sign,w)
    except OverflowError as e:
        print('unknown',name,sign,str(e),dict(w))
        sys.exit()
    assert pt==q
    f,rank=z.address(x,w)
    assert f==d and z.select(d,rank,w)==x
    bill,_,_,ctrl=witness(*args,x,d)
    assert bill[1]==pt[0]
    print('face',name,sign,bill,m,t,k,m==2**k,sorted(free),dict(w))
    print('selected',rank,sorted(x),dict(ctrl))
    out.append((m,t,x,free,k))
(l,t,x,u,i),(m,v,y,g,j)=out
assert t==v and t>=l+m
remove=x-y-u-g
add=y-x-u-g
print('swap',sorted(remove),sorted(add),u==g,t-l-m,'residual',sorted((x^y)-remove-add))
print('charges',[(k,layer.prices[k],args[-1][k][0]) for k in sorted(remove|add)])
