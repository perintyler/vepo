from fixed533 import *
def leaves():
    tree=dict(TREE)
    tree[(900,-1326,-1787,1884)]=2152
    tree[-900,2109]=2152
    tree[-900,2109,-2152]=1654
    def rec(p):
        if p in tree:
            for i in (tree[p],-tree[p]):yield from rec(p+(i,))
        else:yield p
    return list(rec(()))
def main():
    O,F=setup()
    missing=[]
    total=0
    w=Work()
    for p in leaves():
        u=Work()
        try:
            z=attempt(O,F,p,u)
            print('answer',p,z)
            total+=z
        except OverflowError as e:
            missing.append((p,str(e),u['step']))
        w.update(u)
    print('missing',missing)
    print('work',dict(w))
    if not missing:print('total',log2(total),total)
if __name__=='__main__':main()
