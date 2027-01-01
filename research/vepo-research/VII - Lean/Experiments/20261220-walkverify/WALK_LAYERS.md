# Run history checks from parent lists

Import LayerReplay. Each edge goes from child to parent and costs one. Give all graphs the same natural ID order. The traversal accepts cycles, repeated edges and isolated sources. No distance certificate is required.

    open Envelope Envelope.WalkLayers
    #eval generate [(2,1),(1,0),(2,0)] 2
    #eval observe [(2,1),(1,0),(2,0)] [0,2,2]
    #eval WalkLayers.compare [(2,1),(1,0)] [(2,1),(1,0),(2,0)] [0,2]
    #eval WalkLayers.compile [(2,1),(1,0)] [(2,1),(1,0),(2,0)] [0,2]

* generate returns all finite shortest distances, including self. Pair membership is the contract. The order can change with edge order. A missing label in partialSheet at radius k only excludes paths of length at most k.
* observe returns ordered maxima and the raw and reduced answers as optional (ID, total) pairs. Absence includes inputs below arity two.
* WalkLayers.compare accepts arbitrary pairs. None means substitutable under the separated history contract. Some carries a typed counterexample. This concerns the verdict. Different checked books need not select the same witness.
* WalkLayers.compile requires edge inclusion. Outer none means inclusion failed. Some none means interchangeable endpoints and therefore a uniform interval. Some (some p) supplies an executable parent packet as in EMIT.md. For the example above the winning ID stays 0 while the shortcut changes its distance.
* verify es p evaluates the reduced target bit on the augmented graph. For emitted packets, the upper graph returns some true. The lower graph and every further deletion return some false.

When the start never occurs as a child, depth zero suffices. Otherwise count distinct IDs occurring as both child and parent excluding self. Add one if a parent never occurs as a child. This bound is optimal using only the two sets over arbitrary finite directed graphs. The actual traversal can stop earlier on an empty next layer.

    python3.13 -B research/lean/library.py check Envelope.WalkLayers.closed
    python3.13 -B research/lean/walk_layer_controls.py

This is a correctness implementation using lists. The bound counts layers. Generation and the finite winner search have no demonstrated production runtime. These functions cannot detect omitted source links in a consistently incomplete input. Snapshot acquisition, order assignment and native execution stay outside the proof.
