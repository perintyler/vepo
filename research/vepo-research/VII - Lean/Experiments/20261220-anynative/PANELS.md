# Fixed tests for a finite population

Import PanelReuse. A population is a list of possible child-to-parent graphs sharing the same visible IDs and the same order. Graphs need not include one another. Repetitions are allowed. Try the following example.

    open Envelope Envelope.Panel
    #eval do
      let pop := family 3
      let tests := Panel.select [0,1] pop
      IO.println (tests.map fun r : Conformance.Test => (r.word,r.label,r.limit))
      IO.println (pop.map (key tests))

Panel.select builds a fixed list of thresholds. At each insertion it finds one old member sharing the current bit vector. If the histories differ it adds one separating threshold. After selection, compute key tests es on a member es. Two population members have equal vectors exactly when they are substitutable in the separated history model. Always retain the interface and the ordered tests with the vector. Equality under a different panel, or membership of an unknown input, is outside this guarantee.

For k distinct classes the list length is at most k minus one, truncated at zero. The empty graph and n forks from visible 0 and 1 to distinct hidden parents require n tests of this form. This lower bound is for fixed lists of eligible word, target and score-threshold tests. It does not bound arbitrary encodings, adaptive queries or execution time.

For physical graph calculations use printTest pop ids late on each selected test. Each printed extension runs separately. The common cut guards against old sources anywhere in the population. The replays function checks every packet on one member using generated sheets. These results are the same vector wrapped in some.

On stable requests code pairs the vector with the entire status function. readBack uses a representative found in the population. Agreement of codes always suffices. To recover equal codes from observed response agreement it suffices that one world has one ready realizing request per selected test. Total masking can erase differences. Status functions need not have a finite representation, and cache replay assumes the stated weight and capacity inequalities.

    python3.13 -B research/lean/library.py check Envelope.Panel.reuse
    python3.13 -B research/lean/panel_controls.py

The native control projects a disposable merge in memory. Only the original parent graph was stored. No guarantee is made about acquiring the right population, preserving IDs across edits or Rust execution.
