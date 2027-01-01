from front621 import *
import choice621,mixed_callers
def pack(limit):
    def bundle(diagram,edges,start):
        supports=[0,0]
        for k,lo,hi in diagram.nodes[2:]:
            bit=1<<(k-start) if k>=start else 0
            supports.append(bit|supports[lo[0]]|supports[hi[0]])
        packets=[]
        for edge in sorted(edges,key=lambda e:-supports[e[0]].bit_count()):
            mask=supports[edge[0]]
            diagram.work.charge("packet",len(packets))
            if not mask:
                if not packets:packets.append((0,edge))
                else:
                    s,prev=packets[0]
                    packets[0]=s,diagram.combine(prev,edge)
                continue
            choices=[((s&mask).bit_count(),-(s|mask).bit_count(),-i) for i,(s,_) in enumerate(packets) if (s|mask).bit_count()<=limit]
            if not choices:
                packets.append((mask,edge))
                continue
            i=-max(choices)[-1]
            s,prev=packets[i]
            merged=diagram.combine(prev,edge)
            if not merged[0]:raise Infeasible()
            packets[i]=s|mask,merged
        return [e for s,e in packets]
    return bundle
if __name__=='__main__':
    mixed_callers.optimize=choice621.optimize
    for extra,limit in [(56,14),(56,18),(40,14)]:
        print('pack',limit,extra)
        choice621.layout=layout(extra)
        choice621.bundle=pack(limit)
        run([extra])
