import SmallVerify
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive
namespace SmallConflict
open Sharp SupportGap Triples.Rewards LeafCount Guarded
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

def shallow : Plan := .ask 3 (.ask 4 .leaf .leaf)
  (.ask 4 (.ask 2 .leaf .leaf) (.ask 1 .leaf .leaf))

def spine : Plan := .ask 5 (.ask 3 .leaf (.ask 0 (.ask 1 .leaf .leaf) .leaf)) .leaf

def swap (i : Nat) : Bits := fun j => decide (i=j)

theorem smallLeft : Valid (fix 3 false six) (.ask 4 .leaf .leaf) := by
  refine ⟨verified (fewer (fewer sixSupport 3 false) 4 false) (v:=swap 0) ?_,
    verified (fewer (fewer sixSupport 3 false) 4 true) (v:=swap 0) ?_⟩ <;> decide +kernel

#print axioms smallLeft
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
