# Scheduled recovery on saved Vepo probes

Implemented F206 in research/foundations/permutation.py with a maximum-weight set of compatible cuts. Source identities must be distinct and immutable. A hit is disagreement with a requested syntax flag. Each row and each column must already be known to contain one. The caller must explicitly accept this premise. The computation infers unobserved labels and cannot validate the premise.

## Optimization

Use zero-based indices and cut c immediately before position c. Its weight is sum over i≥c of max(0,c−m_i). The smallest relevant prefix is m_c. If a previous cut d is larger than m_c, cell (c,m_c) spans both. Otherwise no shared cell exists by monotonicity. Thus among cuts at most c the optimum is the maximum of the preceding optimum and the weight plus the optimum through min(m_c,c−1). Backtrack to select all queries before processing any changes in indices. This costs O(n²) planning per batch and uses the full F206 proof by dominating its three candidates. Sol cut_challenge independently verified the potential change via ranked deletions. The baseline unrestricted query count comes from [learning matchings by edge queries](https://arxiv.org/abs/2507.03151). Here the weight optimization bundles simultaneous file observations.

The first offline draft accessed a future DP entry at a zero-weight cut. The documentation example exposed it. Bound the predecessor as above, see repair.md and failed-draft.py. The corrected implementation and tests were saved together. No deployed build change.

## Comparison

Run offline.py using Python 3.13 with -B and the Slot's research/foundations on PYTHONPATH. Enumerate every feasible prefix vector through side seven and every cut set. Check the optimum and coverage. Then recover all permutations through side eight by the implementation and compare the three-candidate method of F206. Total 78594 guarded cut masks or permutations.

At n=8 the optimizer needed three or four waves, versus three through six for the simple rule. There were 9216 four-wave optimizer cases. Total reads across the 40320 permutations were 1066848 versus 1064544, respectively. More immediate coverage need not reduce total expected work. Both schedules have worst case 28. Exact depth optimality remains open.

Run native.py with the same environment from the Slot root. It checks saved paths from syntax.json under the new ID. All files parse. Three 9 by 9 cases plant identity, reversal and mixed permutations via expectations. Against a full 81-source truth panel they recover all positions in four batches costing 36, 29 and 34 observations respectively. An invalid panel with no disagreements also outputs identity in 36 observations, illustrating the trust boundary. These are controlled discrepancies, with no claim of observed organic faults or wall-clock savings. 18 native observer calls including the full comparison and false control. Inference unknown.

## Revisions

Parent cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, saved 2e5cf1691e5722492ba25175913d698c0608424a649b5af195c7125305d4adf0, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded edit, immutable readback, explicit Slot sync and matching bytes and modes. Configured vepo check on the saved ID with CHECK_CHANGED_FILES set to the three research files ran formatting only. Cargo.lock environment warning retained. No Rust tests selected. Native syntax on 88 files clean. python3.13 -B -m unittest discover -s research/foundations -v passed 193 tests. Documentation example passed. EVIDENCE.sha256 digest f2101f37f2237200ddb9551712d2d758b72d20d6c4390d6140475c0257229e86.

Next seek exact depth and determine whether occasional false margins admit subquadratic audit overhead.
