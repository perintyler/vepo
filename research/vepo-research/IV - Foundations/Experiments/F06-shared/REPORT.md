# Fewer legal probes can make verification harder

Foundations F06, 2026-12-19. A repeated edit controls several distant fragments. Whether its alternatives grow together or trade length matters even when the number of available choices and the linear rank are identical.

## Result

Take the zero-run literal 0^m in the verified round-one possibility.md endpoint construction, SHA-256 a6eec7c889c22574a5e2ef28dc5648ec2924b5790cae9b446c67637bf0295a13. A file has k≥1 assigned runs, each with two endpoints. Let D=2k, m=2^b, b≥1. Each hidden endpoint length x_i is independently chosen from [0,m−1]. A legal continuation y adds y_i adjacent zeros at endpoint i. Fixed ones separate boundaries. The oracle reports only pass, equivalently y≤t coordinatewise for t_i=m−1−x_i. We must identify every legal continuation's verdict, not the unreachable parts of t. This is a promised black-box experiment. Direct access to bytes or a supplied witness changes the task.

| Legal probes | Rational rank | Distinct residuals | Fixed minimum | Adaptive minimum |
|---|---:|---:|---:|---:|
| All D lengths independent | m^(2k) | m^(2k) | 2k(m−1) | 2kb |
| Each pair (z,z) | m^k | m^k | k(m−1) | kb |
| Each pair (z,m−1−z) | m^k | (m(m+1)/2)^k + 1 | m^k | m^k |

The last two designs reuse exactly kb decision bits. One grows both ends at once. The other moves optional blocks of 1,2,4,… zeros between two ends. The exponential cost gap survives identical rank. At m=4,k=2, complementing reduces the independent rank from 256 to 16 while raising the worst adaptive probe count from 8 to 16. Fewer legal queries remove the informative intermediate tests.

## Proof and planner

Let S be any nonempty finite legal set in the grid. The columns indexed by S have rank |S| since restricting hidden thresholds to S and sorting by coordinate sum gives a unit triangular matrix. Put C equal to the coordinatewise join closure of S including the empty join 0. Replace any hidden threshold t by c(t), the join of all passing probes. The exact same probes pass since c(t)≤t and c(t) dominates each passing probe. Every c in C is obtained at t=c. The response row determines c, hence the row count is |C|. Bottom represents the empty row when zero is illegal, and the row accepting only zero otherwise.

A fixed batch has a unique minimal set. Keep y precisely when it differs from the join of all strictly smaller legal probes. These are exactly the nonbottom join-irreducibles of C. Every other probe is generated from smaller ones by induction. Its answer is the AND of the generating answers, with the empty AND true. For a kept y the two thresholds y and the join of its strict legal predecessors differ only at y. Thus the test is mandatory. This gives a direct implementation by dominance comparisons, without materializing the closure.

If the bits of y are arbitrary positive copies of decision bits, for every coordinate i and attainable nonzero value a, fix its digits to a and all other decision bits to zero. This is the least legal vector realizing that value there. Every vector is a join of at most D such vectors, hence at most D(m−1) distinct probes suffice. Adaptively maximize each coordinate among feasible decisions. Process its distinct bits by decreasing highest occurrence. Tentatively set the next bit to one and leave all unassigned bits globally zero. This is the minimal extension, so success exactly decides whether any such extension is possible. If it fails retain zero. Each coordinate maximum costs at most b calls. Together these maxima form c(t), even if unattainable as one configuration. The full grid attains Db by the information bound. Equal pairs reduce to independent thresholds at the two-end minimum.

Complementary pairs instead form an antichain. Threshold zero gives the empty row. Each legal y as threshold accepts only itself. The empty transcript forces every probe even adaptively. Each nonempty row is exactly a product of nonempty integer intervals m−1−t_right ≤ z ≤ t_left. All such boxes occur, giving the count. If a passing point is supplied, each endpoint of its box can instead be found by ordinary binary search holding other coordinates fixed, in at most 2kb extra calls. This distinguishes two assurance contracts.

## Evidence and lineage

The closure representation uses standard [finite lattice theory](https://www.math.hawaii.edu/~jb/what5.pdf). [Bshouty et al., Theorem 1](https://www.cs.ox.ac.uk/people/paul.goldberg/papers/bggm-sicomp.pdf) learn unions of discrete boxes with access to membership and equivalence queries. Here there are only legal membership tests. The transfer is a fixed-list certificate and an explicit separation for two edit encodings in the same literal family. No novelty claim for lattice generation, box search or the singleton adversary.

Fresh Sol review independently obtained the arbitrary-set proof, the greedy algorithm and the interval count. Replay covered all 526 nonempty subsets of two-dimensional grids of side two and three, the three displayed families for b,k in {1,2}, and 81 ways to wire four digits to three positive bits. Across 102,784 truth-table cells and 4,320 greedy probes the checks passed. Exact recursion explored 13,194 states for sets with ≤8 columns. Larger cases use the proof and explicit certificates. In results.txt each design row gives b, k, kind, rank, distinct rows, mandatory count, adaptive optimum or None if recursion was omitted.

Private F06-shared, Python 3.13.12, no seed. Evidence manifest SHA-256 d9669a732f58f4f4c4c79506a4d865d3c1e903c45178938b28a09047656e09c4. In the run folder execute

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B replay.py | diff - results.txt

Read-only vfr-1219-foundations 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Inherited Delta configured check exit 101. Formatting and Clippy passed. 62+2+1+7+6 passed then 20 passed and three failed in capture_off_isolation. Two explicit nested sandbox denials and one missing file. Later tests unrun. No Rust edits. Direct proofs and Python checks separate.
Next decisive question is whether sparse mixed polarities admit a tighter bound than enumerating every assignment of the sign-conflicted bits followed by the positive algorithm in each slice.
