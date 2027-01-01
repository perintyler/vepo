"""A raw distinction can vanish after ordered reduction."""
from historybranchone_append_control import families,appended
from historyboth_entry_control import view


def run(where,build=False):
    count=0
    for n,bits,g in families(6):
        for i,b in enumerate(bits,2):
            top,raw,reduced=view(appended(n,g),[i,0,n+2,n+2])
            assert raw==int(b)
            if i==2:
                assert list(top)==[n+2] and reduced is None
            else:
                assert list(top)==[i,n+2] and reduced==int(b)
            count+=1
    print(count,"raw and reduced readings")
