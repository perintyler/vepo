from pathlib import Path
from ast import literal_eval
p=[x[:3] for x in literal_eval((Path(__file__).parent.parent/'296-grove/panel.txt').read_text().splitlines()[-3])]
def safe(x,t):
    a,b,e=x
    d=a-b
    for u,v,f in p:
        if x==(u,v,f) or u>a or f>e:continue
        pay=min(a-u,d)
        if b+(t+1)*pay+min(d-pay,(e-f)//t)>=v:return False
    return True
if __name__=='__main__':
    lost=[]
    for x in p:
        good=[t for t in range(1,171) if safe(x,t)]
        if good:print(x,min(good),max(good))
        else:lost.append(x)
    print(len(lost),lost)
