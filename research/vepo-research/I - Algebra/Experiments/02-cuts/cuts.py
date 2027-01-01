import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'01-frontier'))
from oracle import check, stream, oracle, graphs, matrix, product
def single(v,todo,parents):
    return len(todo)==len(parents)+1 and all(parents.values())
def risky(v,todo,parents):
    return len(todo)==len(parents)+1
def witness():
    for n in range(2,5):
        for g in graphs(n):
            d=matrix(g)
            for ids in product(range(n),repeat=2):
                got,reads,stopped=stream(g,ids,range(n),risky)
                want=oracle(g,d,ids,range(n))
                if want!=got:
                    print('first failure',n,g,ids,got,want,flush=True)
                    return
    raise AssertionError('missing negative control')
if __name__=='__main__':
    witness()
    check(single)
