"""Each free mask leaves exactly two choices per free coordinate."""
def run(where,build=False):
    count=0
    for n in range(6):
        cube=range(1<<n)
        for s in cube:
            for g in cube:
                assert sum(not (s^t)&~g for t in cube)==2**g.bit_count()
                count+=1
    print(count,"subcubes")
