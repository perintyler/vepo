from cross628 import *
if __name__=='__main__':
    for lim in [40,600]:
        V,C,D=inputs628('ground')
        w=Work()
        try:
            Q,A=project(V,C,D,w,False,lim)
            print('project',lim,len(Q),w['left'])
            n=counter(Q,{offset+j for j in D},w)
            print('requests',n,log2(n))
        except OverflowError as e:print('limit',str(e))
        finally:print(dict(w))
    for name in ['direct','wide']:
        gc.collect()
        n=projected(name,True,40,True)
        ref=next(int(line.split()[-2]) for line in Path(__file__).with_name('main.log').read_text().splitlines() if line.startswith('count '+name+' True'))
        print('equal',n==ref)
