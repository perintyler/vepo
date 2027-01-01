"""Replay the tiny cases only. Never start the large suite."""
from pathlib import Path
src=Path(__file__).with_name('lens.py').read_text()
src,tail=src.split('\nk=18\nbig=0\n')
assert "('erased'" in tail and "('erased'" not in src
src=src.replace('    if not c[',"""    if not tiny or c['occ']>256: raise ValueError('outside small series')
    if not c[""",1)
exec(compile(src,'lens-small','exec'))
