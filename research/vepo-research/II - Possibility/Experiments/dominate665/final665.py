from witness665 import *
answers=dict(data665("more"))
docs=dict(saved("more"))
for args in trials():
    p=args[0]
    if p in docs:audit(*args,answers[p],docs[p])
