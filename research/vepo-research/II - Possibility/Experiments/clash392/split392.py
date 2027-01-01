from priority392 import *
def trials(R,X,Y,forms,w):
    for v in [2005,2007,1782,2022,2008,2006,1849,1688,1689,206,211,213]:
        opens=[]
        for i,k in product([v,-v],repeat=2):
            A=checked(R,X|{i},w);Z=checked(R,Y|{k},w)
            if not A or not Z:continue
            for F in forms:
                G=checked(R,F|(A&Z),w)
                if G and not G-A-Z and isinstance(attempt(R,A,G,Z,w),list):break
            else:opens.append((i,k))
        print('try',v,opens)
        if not opens:break
if __name__=='__main__':
    V,C,rep,R,L=data();B=targets();w=Work()
    (path,p),=pools(R,B[1],w)
    for g in [1604,1606,1607]:
        print('guard',g)
        trials(R,*scan(R,path,p,1,{1604,1606,1607},g,w),w)
    print(w)
