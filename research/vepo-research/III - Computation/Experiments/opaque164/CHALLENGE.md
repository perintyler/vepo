# Mixed certificates with restricted terminal reachability

UTC 2026-12-19T19:26:25Z. Paper analysis. Inference cost unknown.

Assume the width157 ordered Cartesian probe model, a present original, and the anchored163 report policy. Pay for the F opaque preemptions and the P independent private positions. Write Z for the set of live rows that these private positions leave unwitnessed, and K for the number of direct missing options outside the union of live edit projections. Suppose every option outside that union is missing. Each direct missing option has one terminating column, and each of these K columns can be placed on any live row by filling its prefix with passing choices from a known edit on that row. In particular, every failing option is outside the edit projection of its assigned row. The K columns suffice for all outside-choice observations.

## Exact cost

Remove any original-success obligation already established by the required private observations. When original success means availability and a private observation lies after the original check, that observation establishes availability by the probe order. When the policy demands an explicit success witness, remove the obligation only if the private observations provide that witness. Keep a common-payload obligation exactly when it has a reachable witness and the report requires it.

Partition the remaining terminal obligations into groups, allowing a group only when a single full probe can witness all obligations in that group. With at most the common payload and the original success left, the choices are a joint probe or two individual probes, when feasible. For each group use its eligible rows, meaning those on which such a full probe exists under the report policy. Let m be the number of groups and let ν be the maximum matching size between groups and the distinct rows of Z, with an edge for eligibility. Empty eligibility makes a group infeasible. The certificate cost is

    F + P + min over feasible partitions [K + m + max(0, |Z| − K − ν)].

With no live rows the cost is F. With just the common obligation, let C be the rows with a reachable common word. The bracket is K + 1 + max(0, |Z| − K − 1[C intersects Z]). The same expression applies with the original-success eligible set for a lone original obligation. If an unedited success also establishes original success, the common probe discharges both whenever the common payload is required. When an explicit original witness needs its own probe, use the two-group matching. Even two eligible sets meeting Z can yield ν = 1 if their only uncovered row is the same.

For the lower bound, each direct failure stops its own probe before a terminal. Each terminal probe needed beyond the P private positions can witness its own row once. Assign each remaining terminal obligation to one probe that witnesses it, producing a feasible partition. Its assigned probes witness at most ν distinct uncovered rows. The K direct failures witness at most K more. Any leftover uncovered row requires a further position. For the schedule, place the matched groups on their distinct matched rows and supply the other groups on eligible rows. Place the K direct failures on as many still-uncovered rows as possible, and add any remaining row witnesses with known passing edits. This attains the lower bound for the minimizing partition. An original witness needed for guarded derivation can precede delivery of the derivations without changing these counts.

## Smallest common-reachability obstruction

Use two live rows A and B and one layer with two passing options x and y. A edits x and requires its independent private probe. B edits x and y, with both results derivable from its live witness and the original success. Only A has an unedited word, namely y. Take the original present and require the common payload. Then F = K = 0, P = 1, Z = {B}, C = {A}, and T = 1. The naive F + P + max(|Z|, T) is 2. The true cost is 3.

The A/x observation is mandatory for the independent private result. The A/y observation is mandatory for the common payload. Both are on A, so B needs another probe. Schedule A/y for the common payload and original success, A/x for the private payload, and B/x for the live witness. Two rows are necessary for a nonempty eligible set to miss all otherwise-unwitnessed rows while leaving an uncovered row. Under the width157 assumption of a nonempty edit on each live row, one layer with one option leaves no unedited word, so two options are necessary in the one-layer example.
