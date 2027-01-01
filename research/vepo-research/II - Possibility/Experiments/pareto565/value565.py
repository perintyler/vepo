from dp565 import *
T,P,cap,N=data()
for ties in (True,False):
    w=Work()
    try:
        A=join(T,P,cap,w,ties=ties)
        print('total',ties,len(A),A[0][0],A[-1][0])
    except OverflowError as e:print('abstain',ties,str(e))
    print('charges',ties,dict(w))
