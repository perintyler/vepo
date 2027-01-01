"""Long survivors cannot win on complete old reach, even with several parents."""
from historymany_schedule_control import allcases
from historypadding_split_control import reduced


def run(where,build=False):
    long=changes=0
    for d in range(3):
        for w in [[0,1],[0,0,1]]:
            for _,u,_,a,b in allcases(d,w):
                if len(a[0])>d:
                    assert a[2] is None and b[2] is None
                    long+=1
                if a[2]!=b[2]:
                    assert len(reduced(w))<=min(d,len(set(u)))
                    changes+=1
    assert changes and long
    print(long,"long lists jointly absent,",changes,"short changes")
