Run in a fresh temporary directory with copies of the Python sources and no JSON counters. Python 3.13.12 with assertions.

    python3.13 -B tag.py c1.json
    cp c1.json prior.json
    python3.13 -B align.py c2.json
    cp c2.json prior.json
    python3.13 -B middle.py c3.json
    cp c3.json prior.json
    python3.13 -B direct.py c4.json

Compare in order with first.txt, second.txt, third.txt, direct.txt. A passing upper comparison across the entire first-law simplex prints None. A vertex line is only an inconclusive relaxation. The small floating displays and edge priorities play no role in the exact test. The extra evidence for the outer splits is the certified a=2 and a=6 part of F35 as listed in its REPLAY.md. Never write counters inside the frozen directories.
