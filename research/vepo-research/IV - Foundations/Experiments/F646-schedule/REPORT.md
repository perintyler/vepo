# Fifteen comparisons in four waves suffice on eight anchors

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence d60df495c1ea3c71e01dce52c37b531b1a9c8c3b8e3d30e6df49daa69693682e.

For r=2,D=1 take these four matchings on anchor ranks 0 through 7, with each two-digit term a pair of indices.

    25 46 37
    06 17 24 35
    02 36 14 57
    26 13 47 05

All 196 nonconstant binary words with at most four cyclic transitions have a vertex with at least three crossings. Thus by F637 this panel identifies every legal history. F645 excludes 14 observations by exhausting both possible degree types. The pair obstruction excludes three [waves without repeated endpoints](https://www2.ic.uff.br/~celso/artigos/2025RibeiroUrrutiaWerra-HandbookHeuristics). Thus the two resources are simultaneously minimal on eight anchors.

The search distinguished the two degree-three vertices in any four-wave 15-edge panel. They are nonadjacent. Choose representatives by how many neighbors they have in common, then fill the remaining nine edges. Across 129 labeled completions under this normalization, 62 admitted some cyclic order. These are counts of generated representatives with repeats up to isomorphism, not counts of different graph types. The first example was then partitioned by hand and tested independently. Sol's control, the square of the eight-cycle in step-three order, used sixteen edges.

By F645 put arbitrarily many copies of K_(3,4) between successive anchors, one vertex per gap in each copy. Their edges between i=0,1,2 and 3+((i+w) mod 4) form three pairs per wave w=0,...,3. At n=8+7t this costs 15+12t versus the universal lower bound 14+12t. The one-comparison gap is not proved necessary for t>0. Independent decoding per component uses the same anchor bits.

Python3.13.12 -B -P offline.py and verify.py. 1581032 inclusive units. Inference unknown. Next implement this construction, varying block sizes to support further lengths.
