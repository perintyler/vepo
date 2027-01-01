# Independent challenge, cycle 01

Fresh gpt-6.2-sol blind_dag. Given only finite DAG, observable, proposed sufficient statistic and questions. No implementation, external files or preferred results. Reasoned by hand. Tokens unknown. Three independent challenges.

1. Chain r→q→p→x→y plus r→y. Repair [x,p,q,r] scores x=6 and y=7. Another r flips this to x=9 and y=8. Core still r. A difference of at least two in the added row and an opposite preference are necessary for strict reversal. With at most four vertices and incomparable winners, two potential common descendants remain. The earlier must directly reach both if both are inputs, leaving at most one direction of preference. For comparable winners x→*y a two-step advantage for y requires a three-edge path to x avoiding y. A two-step advantage for x requires an intermediate between x and y, leaving at most one vertex outside that chain, which must reach x directly to be an input. Thus five are necessary for strict reversal by one duplicate. Distinguish removing all extras. Four suffice for that via q→x→y and r→q,y on [x,q,r,r,r].
2. Chain v→a→p→x with v→x. Append q→p,x. On [v,q] the core prefers x=2 to p=3. Dropping v→x changes x to 4 without changing any reachability. Never normalize persisted parent edges this way.
3. New parent lists alone do not extend a restricted summary. Keep a→x→y with z→x or z→y. Same row for a. Append q→z. Pair [a,q] distinguishes x versus y. Must retain DAG access or complete rows for newly referenced parents.

The reviewer accepted sufficiency with fresh complete rows and immutable old edges. The first claim is also a deterministic store regression. The others are graph statements, without claims that every graph occurs in CLI construction.
