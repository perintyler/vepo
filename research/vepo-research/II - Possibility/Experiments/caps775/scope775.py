from caps775 import *
def inputs():
    lines=(Path(__file__).parent.parent/'split774/scope.log').read_text().splitlines()
    inc=min(int(s.split()[3]) for s in lines if s.startswith('bound '))
    slopes={}
    for s in lines:
        if s.startswith("point "):
            slopes[s.split()[1]=='True']=tuple(map(int,s.split()[3:5]))
    return inc,slopes

if __name__=='__main__':
    args,z,d,counts,prices,L,_,_=double()
    inc,slopes=inputs()
    for yes in [True,False]:
        a,b=slopes[yes]
        gc.collect()
        w=Budget()
        sign=z.signs[400] if yes else -z.signs[400]
        try:
            result=exact(z,d,counts,prices,L,inc,a,b,w,sign)
            if result is None:
                print('empty',yes,dict(w))
                continue
            x,h,g,r=result
            assert h<=inc and (400 in x)==yes
            f,k=z.address(x,w)
            assert f==d and z.select(f,k,w)==x
            bill,old,new,ctrl=witness(*args,x,d)
            assert bill[1]==g
            print('ok',yes,h/z.counts[d],bill,r,dict(w))
            print('solution',yes,h,k,sorted(x),dict(ctrl))
        except OverflowError as e:print('unknown',yes,str(e),dict(w))
