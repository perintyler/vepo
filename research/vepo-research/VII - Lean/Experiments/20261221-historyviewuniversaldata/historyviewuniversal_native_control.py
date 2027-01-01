"""Use modeled raw winner classes from a projected graph order as signal keys."""
from historybranchraw_native_control import project
from historybranchword_word_control import view
from historyviewuniversal_tags_control import trials


def run(where,build=False):
    order,graphs=project()
    keys=[]
    for words in [[[2,6],[3,6],[4,6]],[[2,6],[3,6]]]:
        raw=[[view(g,[order[x] for x in w])[1] for w in words] for g in graphs]
        keys.append([raw.index(a) for a in raw])
    assert keys==[list(range(8)),list(range(4))*2]
    cases=[(k,[b,4,*([1]*8)],i,i+4,[0,1,2,3])
           for k in keys for b in range(1,5) for i in range(4)]
    assert trials(where,cases)==[True]*16+[False]*12+[True]*4
    print("All four projected collapses force four slots for four target classes")
