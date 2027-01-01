def reserve(remaining,a,b):
    if min(a,b,remaining)<0 or a*b>remaining:
        raise ValueError('no expansion')
    return remaining-a*b
if __name__=='__main__':
    assert reserve(100,10,10)==0
    try: reserve(300000,1,707521)
    except ValueError: print('prior rejection OK')
    else: raise AssertionError
