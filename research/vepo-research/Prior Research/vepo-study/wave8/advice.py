from build import *
sys.path.insert(0,str(base/'notes'))
import observations
def live():
    original=read(base/'brief/R.json')
    note=(base/'memory/packets/a').read_text().removesuffix((base/'memory/packets/b').read_text())
    assert note.startswith('Historical observation')and note.endswith('\n')
    context='CPython 3.11-3.14 standard JSON decoder'
    item=observations.record(original,context,note)
    current=(root/'clockcase.id').read_text().strip()
    other=read(base/'receipts.json')['B']['pin']
    outcomes={}
    for k,pin in [('origin',seed),('unrelated',other),('changed',current)]:
        packet=editor.packet(pin,original['targets'],0)
        r=observations.recall(packet,context,[item,item])
        assert r['pin']==pin and len(r['observations'])==int(k!='changed')
        outcomes[k]=r
    wrong=observations.recall(original,'other',[item])
    assert not wrong['observations']
    for bad in [dict(item,origin=current),dict(item,origin='invalid')]:
        try:observations.recall(original,context,[bad])
        except ValueError:pass
        else:raise AssertionError('accepted mismatch')
    save(base/'advice.json',dict(note=item,results=outcomes))
    print([(k,len(r['observations']))for k,r in outcomes.items()])
def publish():
    tag='three.psur2dmR-wave8-observations'
    revision=(root/'diagnosis.id').read_text().strip()
    if not head(tag):cli('fork',revision,tag)
    paths={'research/context/'+f.name:f.read_text()for f in sorted((base/'notes').glob('*')) if f.suffix in ('.py','.md')}
    if head(tag)==revision:
        data=json.dumps([dict(path=k,content=v,expected_digest='<missing>')for k,v in paths.items()]).encode()
        cli('edit',tag,'--batch','-','--expected-delta-id',revision,data=data)
    pin=head(tag)
    for k,v in paths.items():
        r=json.loads(cli('read',pin,k,'--json'))
        assert r['delta_id']==pin and r['content']==v and not r['executable']
    (root/'observations.id').write_text(pin+'\n')
if __name__=='__main__':
    live()
    if 'pin'in sys.argv:publish()
