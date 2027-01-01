"""Independently retest the blind challenger proposal using the F01 rank oracle."""
from replay import rank, ball
masks = [0,1,2,4,9,10,11,14,16,20,21,22,28,32,34,35,37,42,49,52]
assert len(set(masks)) == 20 and all(0 <= x < 64 and x.bit_count() <= 3 for x in masks)
bits = [1 << j for j in range(6)]
def dim(points):
    return rank([[int(t & x == t) for t in ball(bits, 2)] for x in points])
pair = dim(masks), dim(masks + [63 ^ k for k in bits])
print("challenger", pair)
assert pair == (20, 20)
masks = [0,1,2,4,8,13,16,18,19,21,22,26,32,37,41,42,44,50]
assert len(set(masks)) == 18 and all(0 <= x < 64 and x.bit_count() <= 3 for x in masks)
pair = dim(masks), dim(masks + [63 ^ k for k in bits])
print("improved", pair)
assert pair == (18, 18)
