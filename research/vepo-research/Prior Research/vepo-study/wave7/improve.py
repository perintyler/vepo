from pin import *
import os
sys.path.insert(0,str(root/'wave6/final'))
import context_edit as editor
os.environ['VEPO_BIN']=str(root/'union')
path='research/diagnosis/witness.py'
before='''        unchecked = supports[0]
        while unchecked:
            bit = unchecked & -unchecked
            unchecked ^= bit
            index = bit.bit_length() - 1'''
after='''        unchecked = supports[0]
        # Every finishing policy checks a singleton. Moving it to the front
        # can only save work. Use this shortcut for values, never for the
        # public first move, where another action could tie and sort earlier.
        if family != initial:
            mandatory = next((e for e in family if e & (e - 1) == 0), None)
            if mandatory is not None:
                unchecked = mandatory

        # Equal links and equal probe parameters give a transposition that
        # preserves both outcome trees. Try the lowest index in each class.
        links = set()
        while unchecked:
            bit = unchecked & -unchecked
            unchecked ^= bit
            index = bit.bit_length() - 1
            link = frozenset(e ^ bit for e in family if e & bit)
            signature = (local_costs[index], probabilities[index], link)
            if signature in links:
                continue
            links.add(signature)'''
requests=[['witness.py',before,after],['witness.py','    @cache\n    def solve(family):','    initial = family\n\n    @cache\n    def solve(family):']]
def build():
    target='three.psur2dmR-wave7-reduction'
    revision=load(base/'one.pin.json')['revision']
    cli('fork',revision,target)
    packet=editor.packet(revision,{path:['_solve']})
    print(editor.apply(target,packet,requests))
    pin=json.loads(cli('op','log','--ref',target,'-l','1','--json'))[0]['new_delta_id']
    content=editor.read(pin,path)
    assert editor.prepare(packet,requests)[0]['content']==content
    (base/'final/witness.py').write_text(content)
    write(base/'improve.json',dict(packet=packet,pin=pin,requests=requests))
if __name__=='__main__':build()
