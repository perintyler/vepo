# Exact communication for verification with one evaluation per vertex

In a finite DAG each vertex v computes an independent arbitrary unknown function with m_v≥2 outputs. Arguments are all direct predecessor states. A root is an unknown constant. A worker who knows the tables sends a message. A deterministic verifier has R batches of single-entry probes to return all realized states, or to reject. Every instance must have a successful message. No message may induce a wrong answer. Local computation is free. All messages, including invalid ones, face the same query cap.

With n vertices and n probes, the exact minimum number of messages is

    P = min_{r∈[R]^n} ∏_{v: ∃ (v,w) with r_v≥r_w} m_v.

Thus the fixed-length bit price is ceil(log₂ P). The product counts each early-used output once, regardless of how many workers consume it. The lower bound even allows adaptive wave membership. With n+B probes any such system needs at least

    P / binom(n+B,B)

messages. If each vertex is separately limited to b_v≥1 entries, the denominator can instead be ∏_v b_v. These relaxations need not be sharp when B>0.

## Construction and geometry

Use a minimizing assignment. Send one state per counted output, in a fixed order using mixed radices. In wave r_w every predecessor is either known from an earlier probe or claimed. Evaluate w on that tuple. Reject any disagreement between claim and observed result. Topological induction over the original graph proves all accepted values are the realized ones. True claims always work.

Equivalently choose a set of vertices S whose outgoing edges intersect every path with R edges. Charge ∏_{v∈S} m_v. Deleting those edges leaves a graph of longest path at most R−1 edges. Label each vertex by one plus the longest remaining path ending there. Conversely each original R-edge path has a nonincreasing step under any assignment and the supplying vertex is counted. This proves the equivalent optimization. Deleting the last vertex of a path alone does not break that path for this purpose.

## Lower bound

On an accepting transcript every vertex's actual entry must be queried. Otherwise change that unqueried value. Inputs to it are unchanged and the same message and replies would now give a wrong required result. Remove duplicate probes using local storage. Draw all table entries independently and uniformly in their alphabets. Analyze one fixed message.

First consider exactly one query at every vertex. On any accepting run, if a query address uses the output of a vertex whose query is in the same or a later batch, it predicts that output. The first such prediction costs a factor 1/m_v in probability. Subsequent demands must agree. To formalize even adaptive choices, simulate the verifier, processing all addresses of a wave before its answers. Store constraints on the future outputs and force each constrained reply when its query arrives. Sample all other replies uniformly. Discard conflicts and incomplete runs. Every accepting real transcript has probability equal to its simulated probability divided by the product of alphabet sizes for forced vertices. The conditional independence used here is of previously unread entries of independently uniform tables under a fixed prior transcript. The same vertex can contribute at most one factor. Each accepting path's product is at least P. The total simulated mass is at most one. Thus a message accepts at most a 1/P fraction of all inputs. A covering set of messages needs at least P elements. Sol proof_price independently obtained this argument by planting uniform realized outputs.

For extra probes, fix in advance a vector of designated query indices, one per vertex. Order probes by wave, breaking ties in a fixed way. Restrict attention to accepting runs on which each designated query is the actual entry. Only designated queries issue predictions and only designated replies can be forced. Other replies are sampled normally. The simulation still applies since the designated indices are fixed and every later designated probe is to a fresh entry. Its labels are the designated query waves. Each vector accounts for at most 1/P of inputs under the given message. On every successful run, the actual indices minus one are nonnegative integers summing to at most B. There are binom(n+B,B) candidate vectors. The union bound proves the result. Per-vertex caps give the other count.

## Implications

A chain with common width m costs m^{floor((n−1)/R)} messages by disjoint blocks of R edges and periodic cuts. In a binary diamond with one source, two intermediate branches and one join, the prices at R=1,2,3 are 8,2,1. One bit about the common source suffices for two batches. At R=1 claiming the root alone leaves two additional independent input choices for the join.

This differs from the number of bits needed to describe an arbitrary transcript. It concerns the information needed before a stipulated schedule can independently reproduce all outputs. Related [redundancy in distributed proofs](https://drops.dagstuhl.de/storage/00lipics/lipics-vol121-disc2018/LIPIcs.DISC.2018.24/LIPIcs.DISC.2018.24.pdf) studies verification rounds versus labels at individual nodes in a distributed model. Here a single common message assists table access, with no local communication limit. Constant outputs can be removed before applying the theorem. Restricted function families can reduce the price, as the necessity of querying the realized entry can fail.

## Evidence

Run python3.13 -B check.py. All 1024 forward-edge graphs on five vertices at R=1,2,3 with widths 2,3,2,5,2 agreed between the path and label prices. For all 512 binary diamond instances and all claimed states through four waves the unique accepting message returned the serial trace. Every valid message covered exactly the predicted fraction. Charge 364840 structural operations. Inference costs unknown. Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot changes. EVIDENCE.sha256 digest 719f130bcc7059f8a39fa3b2b7e4bdf2ff8e2dbb2b71cc89e3fbecaf25afc568.

Next ask how much advice a single additional evaluation can replace when many independent guesses can share a correction code.
