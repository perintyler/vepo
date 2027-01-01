from pins import *
from itertools import permutations
from collections import Counter
import re
def summary():
    r=read('composition')
    keys=set(map(''.join,permutations('SMCR')))
    assert set(r['verified'])==keys and len(set(r['verified'].values()))==len(keys)
    assert Counter(f['owner']for f in r['files'].values())==dict(S=5,M=8,C=3,R=62)
    for path,f in read('standalone')['files'].items():assert r['files'][path]['sha']==f['sha']
    for path,f in read('../wave9/product')['files'].items():assert r['files'][path]['sha']==f['sha']
    log=(base/'combined.log').read_text()
    tests=list(map(int,re.findall(r'Ran (\d+) tests',log)))
    assert tests==[35,17,16,7,60]and log.count('\nOK\n')==len(tests)
    assert 'exit=0' in log
    def counts(path):
        text=(root/path).read_text()
        data=re.findall(r'test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored;',text)
        return dict(zip(('pass','fail','ignored'),map(sum,zip(*(map(int,row)for row in data)))))
    return dict(orders=len(keys),files=len(r['files']),combined_tests=sum(tests),direct=counts('selector.full'),filtered=counts('selector.check'),maintenance_combined=counts('rawpaths.check'))
if __name__=='__main__':
    print(summary())
