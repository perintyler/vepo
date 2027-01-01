from auto613 import run
from normal613 import run as components
from pathlib import Path
from math import log2
if __name__=="__main__":
    components(False,1000000)
    run(False,40)
    run(True,40)
    def read(name,tag):
        return int(next(line for line in Path(__file__).with_name(name+'.log').read_text().splitlines() if line.startswith(tag)).split()[len(tag.split())])
    exact=read("auto","count True")
    assert exact==read("check","total")==read("rect","count True")
    req=read("normal","count False")
    assert req==read("hist","count False")
    print('summary',req,exact,req/exact,log2(req)-log2(exact))
