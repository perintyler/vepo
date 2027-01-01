# Using local dictionaries reverses the singleton result

Fixed three triples of tracefit164, same CLI trace contract as fallback167. Both parties have two local projections. Client receives enough information to select an exact projection for the requested spelling observations, with no requirement to reproduce other bytes. Complete synchronization supplies all projected target bytes, strictly stronger. Zstandard 1.5.7 level 9 as in wire172. Single session transcript lengths including 61 bytes for three Git IDs and protocol selector. No external transmission or timing experiment.

|Triple|Full compressed|Fixed manifest plus request bitmap and header|One-query mean|Ten-query mean|All CLI|Producer singleton mean|
|---|---:|---:|---:|---:|---:|---:|
|021|6076|655|3855.38|4865.24|6200|3364.87|
|604|10325|702|2697.38|6563.68|12637|2125.77|
|513|6635|582|3858.92|5501.57|8379|3402.69|

All one-query and ten-query means beat the cheaper complete projection on the three development triples. All full CLI transfers lose. Client-side index fixed bytes fell from 9212,7346,6557 by exploiting the local projections. Full synchronization also benefits, e.g. 021 drops from 6862. The producer-side column assumes one spelling already requested. It sends its plan only for that spelling. Sol local173 flagged availability of identifiers. Every singleton request includes an ordinal into a dictionary available before the reply or a literal escape.

Use sorted local path union plus transmitted extras. Obtain a candidate spelling dictionary by a fixed regex applied to both local CLI trees. Recognition accuracy is irrelevant for this coding step. The producer sends a bitmap selecting target CLI names and a list of exceptions (2,0,0). Both sides sort those names identically. When target matches a local version or is empty select it directly. When one donor rejection set is contained in the other, use it until it rejects the workload. Only keep two masks on genuinely incomparable paths. Compress control messages using [Zstandard](https://www.rfc-editor.org/rfc/rfc8878). The full baseline chooses the shorter of a single compressed frame with either, both or neither local dictionary and per-file frames with a compact action map. Per-file payloads use the same donor selection, lengths and compression choices as wire172.

Checked all 1723 individual requests. Independently derived producer actions matched the generic client for each. Decoded and verified 7,40,22 distinct resulting projections by traversing all associated roots together. Both complete transfers decoded exactly. Fixed-k means by binomial transform of actual frame lengths. Counts exclude producer-side acquisition and the cost to parse all source, query evaluation and any interactive delays. Trusted data model. Bytes refer to the concrete formats here, without claiming an information lower bound. Tests use overlapping retrospective histories.

Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a, CPython 3.13.12. From Slot bash "$E/replay.sh" passing obligations11 and search14 caches. Stages exercised separately and syntax checked. Evidence ac07b236d4b8a984c4aca356c13e45f019a57b084a775e7777ba0482668f0ef2. Next test unchanged coding and scoring on earlier disjoint intervals with previously unused target midpoints.
