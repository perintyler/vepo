# Learning partial assignments bounds the value of resolving inputs

The previous widening example F171 used a Ramsey threshold. Here the three-coordinate obstruction works for every k≥1920, with a smaller guaranteed fractional deficit. More generally, for any fixed c≥1, color the k-cube so that for each c coordinates **at least one** of their 2^c fixed patterns leaves a face on which the colors are all distinct. The minimum number of colors is

    (1/2 + o(1)) · 2^k.

Pairing each word with its bitwise complement gives the upper bound, since a positive number of fixed coordinates separates the two words. The lower bound follows even for c=o(k).

## A small family of completions

Choose a pattern p_S on each c-set S of coordinates, and call a partial binary assignment acceptable if it never realizes a designated pattern on a fully defined S. This is a partial concept class of VC dimension at most c−1. Put B(n,d)=Σ_{j=0}^d binom(n,j), D=floor(log₂ B(n,c−1)). On n coordinates the acceptable partial assignments all extend to members of a common family of at most B(n,D) total assignments.

This is the mistake-count construction from the [quasipolynomial Sauer lemma of Alon, Hanneke, Holzman and Moran](https://web.ics.purdue.edu/~hanneke/docs/2021/partial-concepts.pdf). Here is the exact bound used. For a current subclass H count all coordinate sets shattered by H, where each labeling needs a witness defined everywhere on that set. There are initially at most B(n,c−1). For the two subclasses H₀,H₁ defined with the indicated value at the next coordinate i, the two counts sum to at most the current count. All their shattered sets omit i. Each double-counted set is also shattered with i adjoined in H.

Visit coordinates in order and predict the side of larger count, with deterministic ties. Only if the given partial assignment specifies the opposite bit, restrict H to that side and emit the opposite bit. Otherwise emit the prediction and leave H unchanged. The assignment stays in H and each correction at least halves the count, which stays at least one. The at most D correction positions determine a whole output string, proving the claim. Sol face_templates separately supplied an approximate construction via forbidden triples and recorded literal choices, summarized in review.md.

## From common completions to distance

Use n≤k coordinates and the patterns on c-subsets of just these coordinates. Call a cube word typical when its restriction is at distance strictly greater than n/3 from every completion in the family. The fraction of exceptions is at most

    ε(n,c)=B(n,D) B(n,floor(n/3)) / 2^n.

Suppose distinct words x,y of the same color never meet on a designated face. The partial word of their agreements on the n coordinates is acceptable. Take its common completion t. On each coordinate where x,y agree, t equals them both. On each other coordinate t agrees with exactly one. Therefore their Hamming distance restricted to these coordinates satisfies

    d(x,y)=d(x,t)+d(y,t).

If both are typical then d(x,y)>2n/3. Three binary words cannot be pairwise that far apart, since a coordinate contributes at most two to the sum of their three distances. Hence if all designated faces are injective then the number q of colors satisfies 2q≥(1−ε)2^k. For n=k and c=o(k), log₂ B(k,c−1)=o(k) by the binomial entropy bound, so D=o(k) and the first factor in ε is subexponential. The ball of relative radius one third occupies an exponentially small fraction. This proves the asymptotic lower bound.

## Quantitative deficit

Designate the pattern maximizing image size for each direction. On each designated face, mark all but one occurrence per color. After deleting the union of marked words, no same-color pair meets on a designated face. Consequently the sum of the deficits in image size over the binom(n,c) designated faces is at least (1−ε)2^k−2q. In at least one direction even the largest parallel image falls short by the corresponding average, whenever positive.

Take c=3, n=1920, q=3·2^{k−3}. The exact integer test gives ε<1/8. Thus the F171 construction works with δ=1/binom(1920,3). Set its wide table entry price to δ/16 and use the same three-stage arms, premium and consumer. The resulting advantage is at least δ 2^{k−3}/2. This bound is explicit but still far from a table one could materialize.

## Evidence and scope

Run python3.13 -B exact.py. The first search hit its 380000-unit limit while trying additional codimensions. Its script and output are retained. The bounded replay used exact integer inequalities for eight chosen dimensions, including 1920, and checked the metric identities on small words in 29929 units. Charge ≤409930 overall. Inference costs unknown. This proof transfers a learning bound to possible-state image counts and speculative schedule selection. It does not require any training examples or statistical model of software behavior.

Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot changes. EVIDENCE.sha256 digest ac4fed82b69549b748a949b9a198f01d7ad3f4bc84e6027f16479b34ab4a2.

Next develop a representation with queryable summaries and prove an end-to-end schedule and verification guarantee at realistic arity.
