from profile import *
for r in trees:
    for t in sub(r):
        if f(t)[0]==f(t)[1] and len(t[1])<size((t,))-1:print(t)
