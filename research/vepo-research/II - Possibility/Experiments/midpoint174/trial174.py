from local173 import *
import local173
def triples174(folders):
    here=Path(__file__).parent
    hist=(here/'history.txt').read_text().splitlines()
    ix=json.loads((here.parent/'history118'/'sources.json').read_bytes())
    iz=json.loads((here/'sources.json').read_bytes())
    assert list(sorted(iz))==sorted(hist[i-8] for i in range(120,241,24))
    for i in range(120,241,24):
        ids=[hist[i],hist[i-16],hist[i-8]]
        yield str(i),ids,[fetch(ix,folders[0],ids[0]),fetch(ix,folders[0],ids[1]),fetch(iz,folders[1],ids[2])]
if __name__=='__main__':
    for case in triples174(sys.argv[1:]):
        print("triple",case[:2],flush=True)
        with patch.object(local173,'triples',lambda _:iter([case])):
            try:local173.run([])
            except Exception as exc:
                import traceback
                traceback.print_exc()
                print("abstain",case[0],repr(exc),flush=True)
