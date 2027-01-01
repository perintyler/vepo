import SmallLeft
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

theorem shallowLaw : Valid six shallow := by
  refine ⟨smallLeft,⟨?_,?_⟩⟩
  · have s := fewer (fewer sixSupport 3 true) 4 false
    exact ⟨verified (fewer s 2 false) (v:=swap 0) (by decide +kernel),
      verified (fewer s 2 true) (v:=swap 0) (by decide +kernel)⟩
  have s := fewer (fewer sixSupport 3 true) 4 true
  exact ⟨verified (fewer s 1 false) (v:=swap 0) (by decide +kernel),
    verified (fewer s 1 true) (v:=swap 0) (by decide +kernel)⟩

theorem spineLaw : Valid six spine := by
  have a := fewer sixSupport 5 false
  have b := fewer a 3 true
  have c := fewer b 0 false
  refine ⟨⟨verified (fewer a 3 false) (v:=swap 0) ?_,⟨⟨tiny (fewer c 1 false) ?_,
    tiny (fewer c 1 true) ?_⟩,verified (fewer b 0 true) (v:=swap 2) ?_⟩⟩,
    verified (fewer sixSupport 5 true) (v:=swap 0) ?_⟩ <;> decide +kernel

#print axioms spineLaw
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
