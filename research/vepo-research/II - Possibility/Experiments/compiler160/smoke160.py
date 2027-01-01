from mix157 import instances,Groups,expand
from workload_paths import *
from workload_geometry import minimum_menu,robust
def run():
    for t,G,r,P,opts in instances():
        groups=Groups(r['paths'],r['rules'])
        H=[expand(g) for g in G]
        profiles=[Scheduler(groups.ids,h.a,h.b,Budget()) for h in H]
        w=Work()
        try:
            paths,core=compile_paths(groups,profiles,w)
            keys=list(paths)
            print(t,core,len(paths),len(minimum_menu(keys,w)),robust(keys,w),w['nodes'],w['added'],w['width'],flush=True)
        except OverflowError as e:print(t,e,dict(w),flush=True)
if __name__=='__main__':run()
