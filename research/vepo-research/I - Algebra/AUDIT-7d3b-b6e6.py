import json,subprocess,pathlib
before='576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a'
after='b6e66f6c1bf475c810d27029ebe5764fa2c8a269496df8cb3bb440cf7e1dbd6e'
rust='7d3b6ebb21d40bc9883bd0eab410047577f7cd05b95dadff65c9b33925df5b8b'
def paths(x): return {l.split('|')[0].strip() for l in subprocess.check_output(['vepo','diff',x,'--stat'],text=True).splitlines() if ' | ' in l}
def get(x,p):
 o=json.loads(subprocess.check_output(['vepo','read',x,p,'--json']))
 assert o['delta_id']==x
 return o['content'].encode(),o['executable']
a,b=paths(before),paths(after)
expected=set(["crates/vepo-core/src/store.rs","crates/vepo-core/src/store/ancestry.rs","crates/vepo-direct/src/lib.rs","research/delta-algebra/envelope.py","research/delta-algebra/test_envelope.py","research/delta-algebra/ENVELOPE.md"])
changed=a^b
for p in sorted(a&b):
 if get(before,p)!=get(after,p): changed.add(p)
assert changed==expected,changed
print('control overlays',len(a),'current',len(b),'modified or added paths',sorted(changed))
for p in expected:
 data,mode=get(after,p)
 assert data==pathlib.Path(p).read_bytes() and not mode and not pathlib.Path(p).stat().st_mode&0o111
 if p.startswith('crates/'): assert get(rust,p)==(data,mode)
print('current Slot matches, Rust unchanged since compiled revision')
assert paths('29da53ff62117d8f94f7ba03e9d71956bffb56854db3e5fbe03763bee1253361')-paths('01265e564a515bf4aee5fb4261121c13ecd6cc7b97a7dc746f734ad851249142')=={'research/joint/ancestry.py'}
