# Disentangling two reasons schedule order can reverse

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 6c986c77123b9090ab7bddd73df619a49ba2a4658050fdb23db18b4c19479eb4. Relax F402 by dividing capacity and continuation by the positive budget L and dropping the final floor. At normalized continuation x the update is

    g_q(x) = min_(integer k≥1) (q + x binom(q+k,q+1))/k.

Indeed k=t+1 indexes the first unfinished layer. Adjacent lines cross at x=1/binom(q+k,q+1) and these crossings strictly decrease, giving precisely the F402 branch rule. Integer output is floor(L g_q(C/L)). This retains the discrete layer degrees while allowing a continuous mass in each layer. See also the [separating systems comparison](https://www.sciencedirect.com/science/article/pii/S0166218X19304974) in F402.

## Extensive reversal

Set B=757171407973747049855. At x=1/B, g_9(x)=1/55 and g_8(g_9(x))=3. Instead g_8(x)=134307514267508/12868033321402991 and g_9(g_8(x))=154224248973134207/51472133285611964 < 2.997. So the smaller round first wins even before rounding. With continuation C=m and L=mB integer the (8,9) order is exact since B is divisible by 55, while floors can only reduce the other order. The gap grows at least linearly with m. This statement varies the continuation as well as L. It does not contradict F404 for fixed finite rounds with terminal capacity one.

## In contrast the relaxed (2,1) ordering never reverses

We show g_2(g_1(x))≥g_1(g_2(x)) on x>0. The left side is concave as an increasing concave composition. On each affine piece of the right side check just its endpoints. These are the breakpoints of g_2 and preimages under g_2 of those of g_1. The inverse at y is (yk−q)/binom(q+k,q+1) for k=floor((q+1)/y)+1, since the breakpoints map to (q+1)/k. Above one both sides equal x+3. Exact rational checks in offline.py through index 2000 cover all endpoints at or above x₀=1/binom(2002,3). Indeed g_2(x)≥x so the preimages at later indices are also below x₀ (more directly g_2(x₀)=3/2000 exceeds the g_1 breakpoints for those indices).

For x≤x₀ use z=x^(1/6)<0.031. Minimizing over positive real k after dropping lower terms gives g_1(y)≥√(2y) and g_2(y)≥A y^(1/3), A=3/6^(1/3) in (1.650,1.651). Hence the left side exceeds 1.851 z. For T=(6/x)^(1/3)≥1900 choose k=ceil(T) in g_2. Then g_2(x)≤3/T+(5T+6)/T³≤1.653 z². For y this small choose k=ceil(√(2/y)) in g_1. The excess over √(2y) is y/2 plus y(k−√(2/y))²/(2k), at most 0.55 y since k≥10. The right side is therefore below (1.819+0.55·1.653·0.031)z < 1.851 z. Sol relax405 spotted a transcription error in the initial question and suggested breakpoint checking after correction.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt, including a bounded survey for widths through sixteen. With saved research/foundations on PYTHONPATH run Python3.13 -B -P on control.py to reproduce control.txt, including F403 integer comparisons and rational guards. 464400 main map calls with replay and fewer than 100 control calls. Inference unknown. Next investigate reversals when width grows with budget and terminal capacity stays one.
