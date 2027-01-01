from source import paths,TIP
from thicket import size,shape
from collections import Counter
f=shape(paths)
print(TIP,len(paths),size(f),sorted(size((t,)) for t in f))
def profile(f):
    for _,ch in f:
        yield len(ch)
        yield from profile(ch)
print('degrees',sorted(Counter(profile(f)).items()))
