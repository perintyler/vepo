# Exterior repairs of short paths require many marked vertices

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9735cf0e19f841f0769c9ae4fd37ac2fc149ad8a7d07db64adaa45a8885983f5.

In a local graph of F638 let k≥5, r arbitrary. Call vertices of degree k or k+1 ordinary, all others high. Mark an ordinary vertex if it has a high neighbor. Consider simple cycles on ordinary vertices and nontrivial simple paths of ordinary vertices joining distinct degree-k vertices, each on at most r vertices.

**Lemma.** Every such path or cycle contains at least k marked vertices. If exactly k are marked, an exterior high vertex touches all k.

Each displayed vertex has fewer than k edges out, so the set is a [fort](https://arxiv.org/abs/math/0311125) for inside evidence. It needs a witness outside. Suppose at most k vertices are marked. An ordinary witness touches k distinct vertices in traversal order. Choose the k−1 intervals between successive contacts on the path or an opened cycle. Each mark counts at most twice. Hence some interval has at most floor(2k/(k−1))=2 marks. Closing that interval through the ordinary witness gives a simple cycle with at most three marks, strictly shorter since we omitted at least k−2≥3 contacts and added one vertex. Sol gave the descent independently. A shortest cycle with fewer than k marks is impossible since it must have an ordinary witness and gives a shorter one. This rules out the ordinary witness in either original shape. A high witness marks all its contacts, proving the statement.

## A boundary case for growth from different roots

Suppose k=5 and the only possible marked vertices of such a path are its two degree-five endpoints, the immediate neighbor of each endpoint and one internal junction. If such a path exists all five positions are distinct and marked. A common high witness touches them. Its degree is at least eight. Otherwise take both endpoints, the neighbor after the first endpoint and the common witness. Each endpoint has an internal neighbor, the ordinary neighbor has two, and the witness has three. This four-vertex set has no inside witness and is too small for an outside one. This argument does not require every intermediate vertex of the path to touch the witness.

Python3.13.12 -B -P offline.py. For k=5,7,9 through ten ordered sites checked every choice of k contacts and every marking of size at most k. A strictly shorter interval closure with at most two prior marks always exists. 1018480 inclusive units. Inference unknown. Next use the lemma to grow truncated neighborhoods without allowing interference from high vertices.
