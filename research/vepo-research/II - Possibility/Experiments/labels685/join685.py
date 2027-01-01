from extend685 import *
def certificate(t):
    V=sizes(t.a)[0]
    opt={206,1059,1151,1849,1852}
    w=Work()
    cuts=[]
    for j in sorted(opt):
        n,rows=extend(t,t.seed|(opt-{j}),V,w)
        cuts.append(min(minimal(rows,w),key=sorted))
    assert all(i.isdisjoint(j) for i,j in combinations(cuts[:4],2))
    print("lb",len(t.seed)+4,dict(w))
    for i in sorted(cuts[-2]&cuts[-1]):
        S=t.seed|{206,1059,1151,i}
        U=V|scope(t.a.obs[i])|{2143,2145,2146,2150,2151}
        probe=oracle(t,U)
        bad=probe.test(S)
        print("probe",i,len(U),len(S),len(bad),dict(probe.w))
        if not bad:print("proof",i,sorted(S));return
if __name__=='__main__':certificate(get())
