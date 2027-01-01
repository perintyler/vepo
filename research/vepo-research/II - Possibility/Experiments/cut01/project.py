from pathlib import Path
import sys
from test_interval import real
words=real()
winner=b''.join(pair[2902>>i&1] for i,pair in enumerate(words))
assert b'fn lookup<T>' not in winner
assert b'fn lookup' in winner
sys.stdout.buffer.write(winner)
