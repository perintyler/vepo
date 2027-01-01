from itertools import product
def oracle():
    for x in [(0,0),(1,1)]:
        answers=set()
        for y in product(range(2),repeat=2):
            if sum(y)!=1:continue
            effect=tuple(i for i in range(2) if y[i]!=x[i])
            answers.add((effect,(1,len(effect),len(effect))))
        print('old',x,'priced',sorted(answers))
        assert len(answers)==2 and all(c==(1,1,1) for d,c in answers)
if __name__=='__main__':oracle()
