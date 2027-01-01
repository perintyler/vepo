from stage693 import instance
from image_direction import directions
from image_certificate import lower
from copy import deepcopy
def reject(role,check):
    try:check()
    except ValueError:print("rejected",role)
    else:raise AssertionError(role)
p,d=instance()
broken=deepcopy(p)
broken.pins={}
reject('unretracted',broken.projection)
broken=deepcopy(p)
c,t,m=broken.records[0]
broken.records[0]=(c,t,(m-{186})|{3})
reject('mask',lambda:directions(broken))
reject('projection',lambda:lower(p,dict(d,retained=sorted(set(d['retained'])-{209}))))
reject('pairs',lambda:p.lower_bound([d['pairs'][0]]*374))
broken=deepcopy(p)
broken.guard=broken.guard[1:]
reject('guard',broken.projection)
