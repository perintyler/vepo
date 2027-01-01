# A certifier with an explicit evidence budget

The new research/foundations/certify.py checks all cells unless called with an independently credible upper bound. It either returns every observed discrepancy in permutation position or rejects. Observation failures and malformed panels are exceptions. In contrast to F207's promise, a panel with no discrepancies is invalid even under all the supported caps.

The guarantee is conditional on the supplied evidence. For the total cap n all n observed discrepancies exhaust the cap. For individually named rows and columns, each capped line is exhausted and all cells outside those lines are separately inspected. F209 gives the matching lower bounds B(n)+n+B(max(0,n−a−b)) with B(t)=binom(t,2) and a,b named line counts, or B(n)+n with the total cap. The trusted intermediate planner always acquires the additional final positives which have not yet been seen. Sol cap_audit checked the initial rectangle accounting. This extends [hidden matching recovery](https://arxiv.org/abs/2507.03151) to conditional certification with invalid inputs. No general novelty claim.

## Independent truth and failure control

Run offline.py with Python 3.13 -B and the Slot's research/foundations on PYTHONPATH. Compare all Boolean panels through side three and every permutation at four and five against every choice of line caps and the total cap. In all 136826 credible cases recovery or rejection matched the truth. Every configured limit was attained on some credible board, with no repeated reads. When the cap was deliberately false, 6416 out of 25904 cases falsely accepted. This is a finite enumeration with artificial inputs, not a statistical model of user mistakes.

Run native.py with the same environment from the Slot root. For 81 clean saved files plant discrepancies via expectations. Run each mode on the identical panel. On the mixed permutation full verification used 81 reads, total cap 37 and the two-row three-column cap 48. On the false F207 promise of no hits, all modes correctly rejected after 81,45,42 reads respectively. Adding an extra discrepancy above the diagonal to the identity makes the total cap false. It escaped that verification and both credible alternatives rejected. 29 native calls including the truth panel. These observations count logical work only. Extra feedback and provisioning the external evidence can have nonnegligible cost. Inference unknown.

## Revision checks

Parent 2e5cf1691e5722492ba25175913d698c0608424a649b5af195c7125305d4adf0, saved 83130c1b2ce38f1e545caccbaa0408715c72f8a213b2b232a7a4b7a8735146b8, base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded edits of three files, Slot sync and byte and mode verification. Configured vepo check on the saved ID with CHECK_CHANGED_FILES covering these paths selected formatting only. No Rust tests, Cargo.lock warning retained. 90 native Python syntax paths clean, 198 tests passed via python3.13 -B -m unittest discover -s research/foundations -v and the documentation example passed. EVIDENCE.sha256 digest 078b2733130d9e4a7fa74e8bd2662c9b735078ec2722d97724a7a1de7e480ace.

Next quantify whether dependence among fallible attestations can preserve any of the savings. How should one allocate repeated independent audits?
