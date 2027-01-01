from credit749 import *
for key,args in cases():
    if key not in [((8,0),1),((8,0),2),((8,0),3),((16,0),5)]:continue
    gc.collect()
    memory()
    w=Budget()
    try:
        t=solve(args,w)
        print("ok",key,t,w["before"],w["dd_nodes"])
        assert t==((35,613063) if key[0]==(8,0) else (3840,1308206768))
    except (OverflowError,RecursionError) as e:print("unknown",key,str(e),dict(w))
