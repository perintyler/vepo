from data617 import *
def extract():
    B=Path(os.environ['BUILD'])
    K,parts,full,indexes,active,files=corpus()
    buffers=parts+full
    rows,err=syn(B,buffers)
    assert not err
    compare(parts,indexes,rows)
    for buf,row in zip(buffers,rows,strict=True):
        for t,l,h,k,items in row:
            if t=='D':assert buf[l:h].decode().removeprefix('r#')==items[0]
            assert 0<k<=len(items) and t in ['D','I','G','R']
    print('records',Counter(t[0] for row in rows[:len(K)] for t in row))
    packet=json.dumps(rows[:len(K)],separators=(',',':')).encode()
    assert len(packet)<16000000
    print('cache',sha256(packet).hexdigest())
    (B/'imports.json').write_bytes(packet)
if __name__=='__main__':extract()
