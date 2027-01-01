import sys
from trial import real
x=int(sys.argv[1])
sys.stdout.buffer.write(b''.join(pair[x>>i&1] for i,pair in enumerate(real())))
