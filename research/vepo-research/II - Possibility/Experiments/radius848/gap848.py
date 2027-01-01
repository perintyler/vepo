from main848 import E,json
def read(file):return {(r['key'],r['tag']):r for r in map(json.loads,file.read_text().splitlines())}
prior=read(E.parent/'joint846/main.log')
for k,r in read(E/'safe.log').items():
    if 'joint' in prior[k] and 'physical' in r:
        a=min(max(i,j) for i,j,n in prior[k]['joint'])
        print(*k,a,r['physical']['radius'],r['physical']['radius']-a)
        assert r['physical']['radius']>=a
