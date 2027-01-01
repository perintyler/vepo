from replay import hist,source
from policy import recover
asked = []
def oracle(u):
    asked.append(u)
    return tuple(hist(u))
predictions,states,n = recover(oracle)
assert n == len(asked) <= 28 and len(predictions) == 96
assert all(predictions[u]==tuple(hist(u)) for u in source)
print("adaptive states",states,"calls",n,"matches",len(predictions),"extra",asked[24:])
