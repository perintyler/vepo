Fresh Sol migrate117, single proof, unknown cost. Asked about independent checker assumptions and minimal tamper.

The lower bound must hold for every possible last member b of C, so take the minimum of the verified per-b counts. At the prefix immediately before b, all of C except b is present and b is absent. Count each direct root once. Each pair must use two distinct roots outside the direct set, with neither root reused across pairs. Its witness must be an actual file outside C in both new_i and old_j. The upper check must validate a bijection over the file universe and evaluate every prefix using the same root IDs and masks. If the claim extends to live evaluations, the endpoint masks must capture all relevant reads, including observations of absence.

Minimal tamper test for a per-b certificate. Set C={a,b}, with x outside C, and use three roots with old-to-new masks i:{a} to {x}, j:{x} to {b}, and k:{x} to {b}. Submit both (i,j,x) and (i,k,x). The checker must reject the reused root i. At prefix {a}, the actual cost is one.

Parent amendment. Those example endpoint supports do not intersect, so replace each tail/head pair u,v by {u} to {u,v}, which are compatible with deterministic lookup and yield the same costs.
