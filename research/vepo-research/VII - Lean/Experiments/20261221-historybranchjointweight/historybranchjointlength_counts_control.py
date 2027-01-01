"""A smaller comparison domain permits much shorter words."""
from historybranchjoint_word_control import joint,model,probes


def run(where,build=False):
    count=0
    for n,i,w in probes(where,6):
        if n==1:
            assert len(w)==3 and joint(model(n,0),[2,4])!=joint(model(n,1),[2,4])
            continue
        short=[i+2,n+3]
        row=[joint(model(n,s),short) for s in range(2**n)]
        assert sum(row[1<<j]==row[1<<i] for j in range(n))==1
        assert row[1<<i]==row[-1]
        longer=w+[0]
        replies=[joint(model(n,s),longer) for s in range(2**n)]
        assert replies.count(replies[1<<i])>1
        count+=1
    print(count,"strict domain and extra-hub counterexamples, plus width one")
