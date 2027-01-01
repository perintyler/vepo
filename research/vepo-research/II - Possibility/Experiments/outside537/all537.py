from outside537 import *
def main():
    mapping,sizes,L=data()
    total=Work()
    counts=defaultdict(int)
    problems=[]
    for j,(_,fixed,C,order) in enumerate(L):
        w,u=Work(),Work()
        index=compile_index(set(order),C,order,w)
        assert index[0]==sizes[j]
        try:z=outside(C,order,index,u)
        except OverflowError as e:problems.append((j,str(e),u['step']));continue
        finally:
            print('cost',j,w['apply'],dict(u))
            total['forward']+=w['apply']
            total.update(u)
            del index
        z.update({abs(i):sizes[j] if i>0 else 0 for i in fixed})
        assert len(z)==1701
        for i,n in z.items():counts[i]+=n
    print('problems',problems)
    print('work',dict(total))
    if not problems:
        print('values',json.dumps(counts,sort_keys=True))
if __name__=='__main__':main()
