# Equal files, exponentially many merge responses

## Round 1 joint challenge

Verified Exchange/round-001 with the exchange tool before reading. Algebra's one-coordinate obstruction survives. The proposed challenge is to a stronger reuse rule, quotienting histories by the current file or any family of current literal answers before a future merge. On a single file with two observed byte values that rule loses an arbitrary bit vector. The cut01 quotient remains valid for its original suffix language of independent fragment decisions.

Fix Git bytes 0, and m independent writer revisions A_i plus anchor B each replacing the same ordinary file by identical bytes 1. A child C_i of A_i restores Git bytes. H_S is the clean flat merge of B and A_i for i in subset S, or B for the empty set. Freeze the build, comparison policy, full IDs and branch order for each comparison. Observe exact bytes of that file and whether its marker literal occurs. Exclude timestamps, provenance, comparison IDs and latency from the output. Require valid, available inputs and complete retained parent edges for the clean theorem.

Each H_S reads 1. Probe i asks for the marker after a new binary merge with C_i. If i belongs to S the unique nearest common ancestor is A_i, so the H side is unchanged and the result is 0. Otherwise comparison uses Git, C_i is unchanged and the result is 1. Thus every continuation row is the complement of S. This is a direct [one-way INDEX](https://theory.stanford.edu/~tim/w15/l/l3.pdf) reduction. A self-contained exact summary for probes P has exactly 2^|P| residual classes, and |P| fixed-width bits suffice and are necessary. A one-file ordered graph reading all m history choices before the probe needs 2^m residuals. This is a lower bound on distinguishable states, **not** a demand to store that many revisions. The writers and reverts take O(m) revisions, and one history can be specified in m bits. A short handle may point into retained external storage. With an index-first variable order, read the probe index and only the selected membership bit. A reduced OBDD on binary probe index followed by history bits uses O(m) nodes (pad invalid indices with refusal).

## Availability and future construction

For fixed known P, retaining S intersect P works. For an externally chosen context from a family, retaining the union of their probed coordinates suffices and is necessary if any context may be requested. If availability itself is observable, record unavailable separately. Up to 3^m response signatures arise if every present or missing pattern and membership combination is independently realizable. An acquisition failure does not demonstrate nonmembership. Repeat required fallible observations as in Computation's coupled-acquisition contract. Preserve errors or abstain if the caller admits abstention. No silent conversion of missing parents to Git comparison is justified.

The independent Sol reviewer supplied a further limit. Equal direct responses to available A_i do not imply equality under legal continuation programs. A suffix may first create its reverting child and then merge it, revealing membership even when no C_i was initially available. The exact stable quotient is equality over every legal future sequence including its observable refusals, by prefixing a common next operation to each continuation. If all probes are reachable this canonical family again has 2^m states. Additional arbitrary histories with the same S need a separate sufficiency proof.

## Native evidence

In two fresh disposable repositories imported from Git d6036f206787580a4b0f6d8548b43e1579589ecf we tested m=3. The pinned clean CLI was 2bb27f6, Python 3.13.12, starting research Delta 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, current c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae. No new research Delta edit. Each fixture made 220 Vepo calls, 34 successful compositions including 24 probes, one intentionally missing ID refusal without an output ref, and guarded writes. All immutable IDs and parents used for compositions appear in first.jsonl and replay.jsonl. Test file README.md, marker PossibilityMarkerOne. Current reads all identical, subsequent rows in increasing integer mask order with bit 0 first:

    111 011 101 001 110 010 100 000

Zero mismatches against preregistration. A single current-value representative errs on 12 of 24 cells. Flat A,B,C and right grouping both read 1, left grouping reads 0. No disagreement with the released algebra witness. A separate breadth-first model checked 2,046 rows and 18,434 probe cells over m=1..10 and counted the residuals of every prefix of the probe list. These are bounded controls, not a native test at m=10. We varied absence of the query handle only, not concurrent garbage collection or object loss. The acquisition and delayed-probe statements are model qualifications.

## Replay

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/exchange05"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    python3.13 -B "$E/oracle.py" "$E/first.jsonl"
    bash "$E/replay.sh"

Run in the assigned Slot at the named base. The script creates a unique fixture in TMPDIR, leaves its path on stderr for inspection and generates fresh provenance. No published artifacts. Manifest SHA-256 a022dbc091566ebd5ba938b2d86ac423cc7a03dc961e853f89fcddb7e5e12078. Inference cost unknown for lead and reviewer. Next question is how much the exact classifier shrinks under certified restrictions on which reverts can coexist.
