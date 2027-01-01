2026-12-19T17:11:48Z

# Independent paper challenge

Work under the registered deterministic column-call model. Count returned row positions. Let (a) be the number of active rows, (m=|E|), and (F,G) the numbers of active rows and columns isolated in (E). Write (r=p-k). The mandatory127 certificate for (a>0) is (C=n-a+m+max(F,G)), which is at least both (n) and (p). For (a=0) it is (n).

## Sharp additive excess

First query all rows in one column. If none is active, return. Query each of (k) other columns at one active row, preferring a sensitive row when one exists. Whenever this reveals a healthy file, retrieve the outstanding private positions in a single additional call if needed. Query all active rows in each remaining column. Calls total at most (p+k). No position repeats, so cost is at most (np), and excess is at most (n(p-1)).

Each scouted column costs exactly the size of its private evidence plus its isolated-column indicator. A fully tested column, including the first when we count only its active rows, costs at most (a-1) more than that same quantity. Inactive observations cost (n-a) altogether. Thus total cost is at most (n-a+m+G+r(a-1)), giving excess at most (r(n-1)).

For the lower bound, use dense sensitivity and keep all rows active. Answer the first call to a column unhealthy if it includes every row, and healthy otherwise. Subsequent calls agree with those choices. Every column must receive a call and every proper first subset forces at least one further call, so there are at least (r) full first calls, all unhealthy. If (h>0) columns are healthy, the certificate is (nh+p-h), and the excess is at least (r(n-1)). If no column is healthy, all first calls were full, and the cost is at least (np) against (C=max(n,p)). This proves the registered minimum over the two upper bounds for all positive (n,p).

## Multiplicative bounds

With (k=0), querying every position gives factor at most (np/max(n,p)) when any row is active, and returning after the first column in the all-disabled case is exact. The dense adversary attains the stated factor.

For (kge 1) write (L=r(n-1)/(p+k(n-1))). The same dense adversary gives factor at least (1+L). If (h>0), then (hle k) and (C=p+h(n-1)). If (h=0), the excess (np-max(n,p)) is at least (r(n-1)) and (max(n,p)le p+k(n-1)).

A second policy improves the upper bound. After the initial all-row query, sort remaining columns by descending sensitive degree among active rows. Scout in that order, preferring an active sensitive row. Spend one additional call only on a healthy scout with outstanding private evidence. Once (k) additional calls have been spent, query each remaining column on all active sensitive rows, using one arbitrary active row if there are none. The first column again contributes at most (a-1) excess observations and scouting contributes none beyond the baseline (n-a+m+G). If any columns remain when the extra calls are exhausted, there are at most (r-1) of them. Let (x) be their maximum active sensitive degree less one, truncated at zero. Each remaining column contributes at most (x) excess observations. Each of the (k) healthy columns that used a follow-up contributes at least (x+1) private observations, so (Cge m+Gge p+kx). The function (x/(p+kx)) increases in (x), and (xle n-1). Dividing the excess bound by (C) gives a cost factor at most (2+(r-1)(n-1)/(p+k(n-1))). If the budget is never exhausted or there are no remaining columns, the factor is at most 2 by the first-column bound alone.

Together, the lower and upper bounds on the worst deterministic factor differ by at most one. The additive result also supplies the upper bound (1+r(n-1)/max(n,p)). These bounds identify the order of the factor but leave its exact value for (kge1) unresolved.

Paper proof only. One assignment. Inference cost unknown.
