from front621 import *
import choice621,input621,mixed_callers
for wbtest in [input621,choice621]:
    print('test',wbtest.__name__)
    mixed_callers.optimize=wbtest.optimize
    for extra in [0,56]:
        wbtest.layout=layout(extra)
        run([extra])
