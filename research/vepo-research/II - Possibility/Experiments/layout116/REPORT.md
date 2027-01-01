# Small independent peak certificates without frontier computation

On all five endpoint112 instances, direct scheduling attains and proves the optimal peak from schedule115, using **five two-root paths total** beyond directly forced charges. No cardinality data, per-pair choices or witness orders supplied. These are exactly the same data used to design the method. No independent generalization claim.

Find the largest gap between distinct new endpoint mask sizes including zero, breaking ties toward higher sizes. Intersect new masks at least as large as the high end of this gap. Call the intersection C. Greedily construct a backward order minimizing the change in miss cost at each step. For every possible last digit b of C, just before its addition let X be C without b. Every root whose old mask intersects X and whose new mask contains b must miss. If below the current peak, try disjoint pairs of still uncharged roots. The first has old mask meeting X and new mask containing some free digit z outside C. The second has old mask containing z and new mask containing b. A missing z charges the first and a present z charges the second. Distinct root indices prevent double charging. Witness paths can differ for each b.

For a surviving improvement try X and add the single best strictly improving free digit if one exists. Extend greedily both ways. Check every prefix cost on the endpoint formula and a peak independently by concrete closure. On 021 the special b is 108. On 513 it is 53. Both improve by one. On 604 and 615 the pairs prove the backward greedy order optimal, while on 402 directly forced roots suffice.

|Pair|Peak|Cut probes|Charged schedule incidences|One insertion round incidences|Insertion moves|
|---|---:|---:|---:|---:|---:|
|402|1326|51813|29126|69295|2070|
|513|1142|58495|82815|127113|3080|
|604|1259|105638|90400|215254|6320|
|615|1155|86621|79560|187990|5256|
|021|2317|362826|358942|557561|22650|

A [best insertion neighborhood](https://jesussanchezoro.github.io/publications/duarte2018a.pdf) from backward greedy attains every optimum within the first round, using peak then integrated misses. This adaptation has no accompanying lower bound. The proof wins on certification. The operation columns describe different primitives and exclude overhead, rescoring checks and graph discovery. No blanket savings claim. Eight-round limit and full first-round recost in logs.

Sol layout116 gave the limitation. With a forced crossing plus n disjoint length-three paths between two forced terminals, only the direct crossing is charged yet the cut must cost n+1. Verified through five paths. On 192 random tiny adaptive graphs (11601), exhaustive subset DP agrees with all certificates. 115 proved, another 70 optimal orders unproved, seven higher peaks. All best-insertion scores checked by exhaustive neighborhoods. The method should report bounded intervals when proof fails.

Private 47e5dd96b54a3d92947a6ecb597840dc2498b267b0995fe217a8bc457dec7d5e, frozen whole87/moment88 and spelling model of endpoint112. CPython 3.13.12. From Slot bash "$E/replay.sh" for layout116. Stages exercised separately, wrapper syntax checked. Evidence 346eb2c464b7f36d924ee39fe5d3157319be851501cf87865860f38d082421cb.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next integrate direct schedule synthesis and an independent portable certificate checker with actual file paths and the exact user-visible endpoint read convention.
