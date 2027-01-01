from pathlib import Path
import hashlib,json,random
here=Path(__file__).resolve().parent
parent=here.parent
note="""Historical observation for this exact target. Five independent suites failed on a valid reference by predicting the JSON decoder's nesting limit from a fixed depth or sys.getrecursionlimit(). Even depth 10000 decoded here on CPython 3.14. Protect portability by avoiding that assumption.\n"""
def prepare():
    # Block random assignment within successive author pairs.
    rng=random.Random(946732)
    arms={}
    for pair in ['ab','cd']:
        treatment=rng.choice(pair)
        for k in pair:arms[k]=(k==treatment)
    packet=(parent/'AUTHOR').read_text()+'\n'+(parent/'brief/R').read_text()
    for k,arm in arms.items():(here/'packets'/k).write_text((note if arm else '')+packet)
    (here/'key.json').write_text(json.dumps(arms,indent=1))
if __name__=='__main__':prepare()
