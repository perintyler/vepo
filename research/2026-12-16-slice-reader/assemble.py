"""Rebuild the single private code reader from cached Git data, completely offline."""
import sys,os,tempfile,json
from pathlib import Path
def render(cache):
    src=Path(__file__).with_name('reader.html').read_text()
    data=(cache/'source.json').read_text()
    assert src.count('__BUNDLE__')==1
    assert len(json.loads(data)['files'])==176
    with tempfile.NamedTemporaryFile(mode='w',dir=cache,delete=False) as tmp:
        tmp.write(src.replace('__BUNDLE__',data.replace('<',r'\u003c').replace('\u2028',r'\u2028').replace('\u2029',r'\u2029')))
    os.replace(tmp.name,cache/'reader.html')
if __name__=='__main__':render(Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'.cache/vepo/reader-26126')
