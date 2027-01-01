"""Read the exposed bit using a threshold continuation."""
from historybranches_structure_control import families
from historyfrontier_verify_control import raw


def run(where,build=False):
    count=0
    for n,bits,g in families(6):
        for i,v in enumerate(bits,2):
            for cost in range(4):
                assert raw(g,[i,1],[cost,1,1])==(cost>=2-int(v))
                count+=1
    print(count,"continued root verdicts")
