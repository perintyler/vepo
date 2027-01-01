# Exact discretization of noisy investigation capacity

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 05b01a94dc8ab11d4d70a80d15edaa7351099242e3cef2dcac9f41d29edf63e6. Take F400's disjoint split model with common radius h>0, arbitrary centers inside [h,1−h] and disjoint interval interiors. A worker chooses a prior and ≤a actions paying in [0,1]. The response is the numerical optimal advantage with closed adversarial noise interval [−δ,δ], δ>0.

**Theorem.** For guaranteed identification with arbitrary feedback rounds, each worker is equivalent to assigning a nonnegative integer z_i to every candidate, subject only to

    Σ_i z_i ≤ L = ceil(h/(4δ))−1,     number of positive digits ≤ a−1.

The noiseless reply is the hidden candidate's digit. This includes exact threshold ties. It is a bounded-total generalization of subset tests, where the constraint on positive labels reflects menu size.

## Converse

At prior p the integrand on reference posterior x is a maximum of ≤a affine functions 2[(1−p)(1−x)u_0+p x u_1]. It has ≤a−1 slope jumps of total ≤2. By the disjoint tent formula of F399 the nonnegative scores y_i sum to ≤h/2 and at most a−1 can be positive. The adversary can return (2z_i+1)δ with z_i=max(0,ceil(y_i/(2δ))−1). Each positive digit costs strictly more than 2δ times that digit. The all-zero assignment also meets the bound. This is a legal adversary at every node, even when two closed intervals just touch.

## Achievability

Handle zero budget by a constant task. Otherwise choose 2δ<s<h/(2L). Set w_i=4sz_i/h and b=Σ t_i w_i, c=Σ (1−t_i)w_i. Their sum is below two. Select 0<p<1 with b≤2(1−p), c≤2p. Order positive weights by center. For each prefix P, including empty, use one action

    ((b−Σ_(i in P)t_i w_i)/(2(1−p)),  (Σ_(i in P)(1−t_i) w_i)/(2p)).

These are legal rewards. The maximum envelope equals b(1−x)+Σ_i w_i(x−t_i)_+. Each gap equals sz_i since other hinges give zero. Nearest rounding after division by s is exact. Sol code401 independently obtained this construction.

Consequently if later rounds can distinguish C remaining candidates, a current q-worker round can assign a matrix of words with at most C copies of each word and each worker meeting both budgets. This is necessary by the converse adversary and sufficient by decoding then invoking the continuation on the detected class. Start with C=1 after the last round and truncate capacities at the actual catalog size. The same argument permits different budgets per worker.

## Verification

Python3.13.12 -B corrected.py reproduces second.txt. Across seven ratios including exact integer boundaries, all 548 assignments to four candidates were tested under two spacing rules with both noise endpoints and zero. The original assertion incorrectly compared each converse digit to its assigned digit under a spacing chosen to spend unused budget. See AMENDMENT.md. Aggregate feasibility always holds. With common full-budget spacing chosen as in corrected.py, individual digit equality also holds. 170312 units with replay plus 750000 reserved for the superseded attempt. Inference unknown. Next solve the parallel word allocation without enumerating matrices.
