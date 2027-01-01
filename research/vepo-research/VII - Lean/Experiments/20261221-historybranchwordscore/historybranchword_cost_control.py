"""The excess root cost is the number of missing shortcuts minus one."""
from historybranchword_word_control import product,model,sites,distances,answer


def run(where,build=False):
    count=0
    for n in range(1,7):
        for s,g in product(range(2**n),range(1,2**n)):
            h=model(n,s)
            w=sites(n,g)
            a,b=[sum(distances(h,i)[c] for i in w) for c in [0,1]]
            assert (a,b)==(len(w)+1,len(w)+(s&g).bit_count())
            assert answer(h,w)==min((a,0),(b,1))
            count+=1
    print(count,"nonempty word score comparisons")
