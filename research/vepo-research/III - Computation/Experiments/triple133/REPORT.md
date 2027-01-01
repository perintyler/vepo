# A three-policy construction through the parity boundary

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Correction to survivors132: the persistent term for (n,n),(1,1) is n+3 as Sol originally wrote, since 1+2n+2−n=n+3. My proposed arithmetic correction was wrong. The constant-gap observation, the separate growing-gap example and exact pair formula stand.

## Guarantee

In the common-order adaptive covering model of critical131, three policies with m remaining mistakes of each direction can collectively cover every binary word of length **floor(7m/2)+2** for every m≥1. This is a lower bound on horizon. Optimality is open outside the finite checks. The [symmetric adaptive covering game](https://arxiv.org/abs/0909.0029) has only one error allowance per policy. Here switching between exposures of two distinct counters is essential to the construction.

Write x and y for both the outcome types and their counts. Exposing x means predicting so that outcome x incurs a mistake. A exposes x and B exposes y. Sol's policy C exposes x when x≤y, otherwise y. If C has spent u,v, then u≤y+1, v≤x, u≤x, v≤y. Put h=floor(m/2). Switch to just A,B when min(x,y)≥h+1. The elapsed time plus the pair horizon from survivors132 is 3m+1+min(x,y), enough.

If A dies first x=m+1,y≤h. C remains live. Elapsed plus B,C horizon is 4m+2−v−max(u−y,0). If B dies first the corresponding expression is 4m+2−u−max(v−x,0). These guarantee 4m+1−h in the first case and 4m+2−h in the second. This suffices for odd m. In the even case m=2h, only y=v=h and u=h+1 in the first case could fall short. That forces the first h pairs of outcomes to be xy repeated. Indeed every y came when x was strictly ahead and each of the first h+1 increments of x occurred with x≤y. Therefore it suffices to intervene when x=y=u=v=h, a state Sol isolated.

## Repair for the balanced exception

At this state A,B,C have capacities (h,2h),(2h,h),(h,h). Need 5h+2 more rounds.

* First expose x,y,x respectively. If y occurs, keep the same choices until an x occurs or B dies. With both outcome types observed, A,B together suffice by the pair formula. If B dies after h+1 consecutive y outcomes, A,C have horizon 4h+1.
* If the first outcome is x, expose x,y,y until either y occurs or there have been h total x outcomes. If y occurs A,B suffice as above. After h consecutive x outcomes the capacities are (0,2h),(2h,h),(h−1,h).
* Now expose y,x,y until a y occurs or B dies. If B dies there have been 2h+1 further x outcomes and A,C have horizon 3h, enough since h≥1. Otherwise after s additional x outcomes and then y, the state is (0,2h−1),(2h−s,h),(h−1,h−1) with 0≤s≤2h. Expose x,y,y once. On x use B,C. On y use A,B. Either pair has horizon at least 4h−s. Counting h+s+2 elapsed in this subproblem gives 5h+2.

A suffix pair can track its capacities from the common history. Even where the encoder picks just one policy, its behavior can be simulated without receiving a new index during the run.

## Attempts at the converse

With S the sum of all six capacities and M the maximum, consider max(best pair horizon, floor((S+M)/2)+2). A majority charge decreases S by at least two but this proposed upper bound fails. At (0,0),(1,2),(2,2) it predicts six, while seven are feasible. Even adding one to the pair term fails at (1,2),(2,1),(3,3) with ten versus nine. An independent choice of continuation can outperform both static potential terms.

Python 3.13.12. Run nice -n 15 python3.13 -B on test.py, second.py, tri.py, repair.py in turn. Each initial sweep checked sorted unequal states up to maximum seven or nine. Equal states through nine and balanced continuations h=1 through 5 match the construction exactly. The repair enumerates 121,200 terminal inequalities through h=200. None of these checks proves an upper bound for all m. Next analyze the adversary that can deliberately spare a majority to weaken a favorable pair.
Evidence manifest SHA-256 a30ab45bbf8ff35253e9fa971e055e5293c3c5f753f781c0a7e25dc8531ff9f7.
