# Probe sooner after a small disclosure

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Hidden scanner as virtual221. Same O(√N) additive cost. Improve the leading upper coefficient to at most **476873519/1800000000 < .26493**. Compared with [adaptive coverage](https://arxiv.org/pdf/1003.3967), an observed large set here makes testing those hypotheses less urgent, because many affected rows can be spared when recovering from bad predictions.

## Rule

Let support be the set of registered target rows whose A/B fork would receive a definite assignment from one row's complete disclosures. Include its own row if applicable. Use r=.27, c=.3998, s=.4809 and g=(1+s²)/2=.615632405. Keep virtual221 with these c,g. In addition force through sx on a direct assignment from any external paid source whose support has fewer than rN members. Use the same pending rechecks. Keep the ordinary high-impact trigger with threshold h=ceil(√N). As before ignore early pilot information except templates, stop tentative work on inconsistency and use genuine proofs only for service.

## Two owners

With m=2 a target having just one external witness, outside the two owners, must have an optimal owner as that witness. The supports of the two owners cover the registry. At most one can be small. Thus fewer than rN targets require the single-witness estimate B=1/4+s²/12 for a small source. For a large source use A=1/4+c²/12. For multiple witnesses the two witness220 estimates remain valid since additional forcing is bounded by gx. Write L for the larger of A and those two estimates. The aggregate bound L+r(B−L)₊ is .264927637 rounded up.

## Three owners with two pilot templates and a hidden C

Use d for the optimal C owner. As in virtual221 consider true A/B witnesses to d only, fixed before priorities. The expected count of actual C targets on this branch is O(√N) by the independent pilot. Non-C-owned forks have coefficient E=1/4+(g−c)g³/12. For a C-owned target of priority x with other required owner e, condition on d,e below x. If every true A/B witness of d is small, a single witness now guarantees tentative termination when d<s x or d is earlier than that witness. Indeed at d's priority it must be paid or have a direct paid witness. Any such witness is small. Thus conditional termination probability is at least g by virtual221. The coefficient on this branch is at most max(E,1/3−g/9).

Otherwise fix one large witness W before seeing priorities. For C-owned targets, the basic probability p=(1+c²)/2 still applies and gives H=1/3−p/9. For those also in W's support improve it as follows.

When x>g and W<x, either tentative work has ended by x or W was reached. In the latter case W is paid or directly assigned correctly. If more than h of its targets were still unknown, the high-impact trigger at its priority made it pay. With at most h exceptions all later targets in its support therefore avoid a tentative ordinary probe. Accelerated forcing cannot reach x>g, and any later recovery before C pays only through d<x. Known-three restart has both required owners below x. The h exceptions are a pathwise additive charge for this one fixed W.

Conditional on d,e below x, W<x has probability x or one if W=e. On its complement the original bound p applies under the conditioning on all identities below x, as Sol requested. Thus the conditional probability of sparing this target is at least p+(1−p)x on x>g, modulo the separate exceptions. Integrating x² times this extra term gives coefficient J=H−(1−p)(1−g⁴)/12. At least rN targets are in the support so the overall bound on the large-witness branch is

    (1−r) max(H,E) + r max(J,E),

plus the ordinary O(√N) additive costs including rare C targets. This is at most .264928465. All other branches retain virtual221's bounds of at most 1/4 leading coefficient for the ordinary three-owner scan, one-template pilot or m≥4. The maximum is attained by the small-witness ledger, without a matching instance claim.

## Finite checks

Python 3.13.12. test.py all evaluates 577883 coefficient triples. verify.py all recomputes exact inequalities and checks 1010400 priority grid cases including W=e. These test the charging identities and assumptions on witness membership. They do not rank practical parsers. Next ask if scanner realizability permits a joint lower bound above .25.
Evidence manifest SHA-256 8ac5c144a82e34c3c78ff8fa017e150a4ea81fb52ff61d6691c71b3a01439a28.
