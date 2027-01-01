# When a deadline makes storage scarce

F551. For one chain of n paired changes stored once in pages of b slots, set M=ceil(n/b), P=ceil(2n/b). The deterministic minimax in r committed waves is M+ceil((P−M)/(2r−1)). Charge each skipped page to the final wave and side of its diagonal partners. A single minimum-size layout attains this for all deadlines.

F552–553. For independent chains, two waves, arbitrary partial pages, let each normalized length be 3k+z with 0≤z<3. Sum 4k+min(2z,z+1) and round up once. This is the optimal worst number of pages read. A Hall argument applied to the possible demands and copies of site labels proves that whole-page lengths retain their individual roundings.

F554–555. Sol overturned the first candidate storage obstruction. Three chains of five at capacity three do admit ten stored pages with eight reads in two batches. However, for b chains of length 3b−1 with capacity b≥3, allowing one extra stored page above the minimum 6b−2 achieves 4b−1 reads. Compactness costs at least one more, with equality at b=3,4. Next test whether the cost of that single page grows with b.

Saved 70378de89d70d267a8677b21f20114e53df920a2ed4c8eaa97b4283b6ac1ff5a, base d6036f206787580a4b0f6d8548b43e1579589ecf. No change to the F550 implementation. verify-through555.py --recent checked through-555 evidence, 1155 ledger rows, 272 immutable paths and five study outputs with one-pass allowance 1923302 already counted in studies.
