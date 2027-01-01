from policies import *
def expanded(c):
    edges=[r['vs']for r in load(base/(c+'.json'))['pairs'] if r['status']=='hit']
    probes=load(base/(c+'.probes.json'))['probes']
    out=compare(edges,probes,choose,16)
    print(c,{k:len(r['trace'])for k,r in out.items()},flush=True)
    write(base/(c+'.full.json'),out)
if __name__=='__main__':
    for c in modules:expanded(c)
