from extreme_control import dist
def score(t,x):return (len(t)+len(x)-dist(t,x))//2
def profile(t,l,w,r,a,b,p,q):
    return [score(t,l+x+w+y+r) for x,y in ((a,b),(p,q),(a,q),(p,b))]
def run():
    for words in [("XY","","","X","","","X","Y"),("XXYY","","G","XX","Z","Z","XXX","YYY"),
                  ("XXXYYY","","G","XXX","A","B","XXX","YYY")]:
        v=profile(*words)
        print(words,v,sum(v[:2])-sum(v[2:]))
if __name__=="__main__":run()
