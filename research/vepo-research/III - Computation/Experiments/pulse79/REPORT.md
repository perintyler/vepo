# A common carry schedule for independent threshold verdicts

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Start W lanes at independent integer scores with magnitudes below 2^L. On each event supply independent changes from −2 through 2 under the same magnitude promise. Return a W-bit mask of nonnegative scores, including zero. Assume a word holds W bits and packed masks arrive directly. This is a simple packed application of redundant arithmetic and oblivious simulation. [Vitányi](https://doi.org/10.1137/0214001) and [the augmented case](https://ir.cwi.nl/pub/2528/2528D.pdf) give stronger real-time counter results in tape models. No priority or unrestricted binary lower bound.

## Construction

Represent each score as Σ 2^i dᵢ. Initialize signed magnitude bits with digits in {−1,0,1}. Add the supplied change at zero. At event t starting at one, normalize level i when 2^i divides t. Process low to high including all received pulses. For a total v, send trunc(v/2) toward zero and leave v minus twice that amount. After normalization the digit is ternary. Otherwise retain the received change without a pulse.

Level zero receives at most two in magnitude. A higher level receives at most one unit strictly between its normalizations and one unit at the next normalization. Hence each pre-normalization magnitude is at most three, each outgoing magnitude at most one and each stored magnitude at most two. At a scheduled top update the lower ternary residues alone do not exclude a top carry under this promise. A further argument or guard is required.
Evidence manifest SHA-256 b8155369b0b48f286362ea0e906db60cb7ad5048e9faa1bf6bff034431db0a48.
