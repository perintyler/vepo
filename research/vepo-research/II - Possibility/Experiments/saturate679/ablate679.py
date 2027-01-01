from strong679 import *
a,b=anchor()
p=predicates(a,b,*cached(),Work())[0]
for name in ['none','bytes','paths']:
    print('use',name)
    t=Necessary(a,b,Work())
    t.critical(a)
    t.eq={k:v for k,v in t.eq.items() if name==['paths','bytes'][k[1]]}
    try:strengthen(a,t,p)
    except OverflowError as e:print("unknown",repr(e),dict(t.w))
