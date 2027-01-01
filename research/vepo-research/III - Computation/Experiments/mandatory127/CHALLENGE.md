2026-12-19T17:09:10Z
# Independent paper challenge

The sharp deterministic competitive ratio is 3/2. Inference usage is unknown. This argument uses the registered single-cell model with at least one column.

Write a = |A|, e = |E|, and let r and c count the rows and columns incident to E. For a > 0, set m = max(a − r, p − c). The certificate size C = n − a + e + m follows by taking one failed probe per inactive row, every compulsory cell, and enough additional probes to witness the isolated active rows and columns. Pair isolated endpoints where possible and use witnesses on either side for any surplus. Thus C ≥ n − a + p + e − c ≥ p. If a = 0, exactly n failed probes suffice.

## Online policy

Probe D cells with both row and column unobserved until there are none. Let t and x count the successful probes with healthy and unhealthy columns respectively. Then probe every still-fresh row with an incident known healthy column there. Such a probe either discovers an inactive row or belongs to E. Every still-fresh active row is isolated in E, since it has no D edge to either a fresh column or a known healthy column.

Let K count these still-fresh active rows and i count E-incident rows among the x rows first observed via unhealthy columns. All other E-incident rows were observed by compulsory probes, so K = a − r − (x − i). There are b = p − t − x fresh columns.

The policy may next choose probes of fresh columns along D from known active rows. Let y and z count the unhealthy and healthy outcomes of these probes. When this phase ends, pair fresh rows and fresh columns, retaining the column after a failure. Once one side is exhausted, witness the remaining endpoints. If all rows fail, stop with n probes. Otherwise, once the statuses are known, query every remaining compulsory cell exactly once.

The active noncompulsory probes number at most x + y + max(K, b − y − z) = max(a − r + i + y, p − t − z). Inactive rows each cost one probe. Hence the excess over C is bounded by the larger of i + y + (a − r) − m and c − t − z. The second term counts the still-fresh E columns.

Set f = floor(p/2). If x ≥ p/2, skip the incident-column phase. Then b ≤ f. Each of the i rows supplies a distinct E cell apart from the first t compulsory probes, so i ≤ e − t ≤ e − c + b. Also i ≤ x. Thus 2i ≤ x + e − c + b = p − t + e − c ≤ C. The column excess is at most b.

If x < p/2, probe eligible incident columns until x + y = f or no eligible column remains. The row excess is at most f. The column excess is zero if there is no eligible column, since every fresh E column has a known active neighbor. Otherwise the column excess is at most p − t − f − z. These bounds suffice when p is even or t + z > 0.

For p = 2f + 1, x + y = f, and t = z = 0, make one extra incident-column probe exactly when a column is eligible and n ≤ x + f. Both excess bounds are then at most f + 1, which suffices whenever C ≥ p + 1. If C = p, the certificate identity implies n = a, e = c, and m = p − c. Without the extra probe, the column excess can exceed f only when all f + 1 fresh columns belong to E. Then c = f + 1 and r ≤ x, giving n = a ≤ r + m ≤ x + f, so the extra probe is taken. If it succeeds on a healthy column, the column excess drops to f and the row bound is unchanged. If the column is unhealthy, row excess above f requires i = x and a − r = m. Since there had been no healthy probes, all E-incident rows were among those x rows and r = x. At most f columns can now belong to E. This gives n = a = r + m ≥ x + f + 1, contradicting the rule for taking the extra probe.

Thus the policy costs at most 3C/2 on every instance.

## Adversarial lower bound

Take two active rows, two columns, and D = {(1,1), (1,2)}. If the first query is in row 1, make its column unhealthy and the other healthy. If the first query is in row 2, make its column healthy and the other unhealthy. In either case E has one cell and the unique two-query certificate consists of that cell and the opposite row in the opposite column. It excludes the first query. Any deterministic correct algorithm therefore costs at least three queries on one of these inputs, against a certificate of two.

No numerical checks were used.
