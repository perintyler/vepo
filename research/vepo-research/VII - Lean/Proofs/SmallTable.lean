import SmallLower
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

def code : Nat := 3216203990417678766699268935775086190804636138146159053092

def position (x : Bits) : Nat := Guarded.idx x + 32*(x 5).toNat

def six : Energy := fun x => Int.ofNat ((code >>> (3*position x)) % 8)-4

theorem sixSupport : Supported [0,1,2,3,4,5] six := by
  intro x y a
  simp [six,position,Guarded.idx,a 0 (by decide),a 1 (by decide),a 2 (by decide),
    a 3 (by decide),a 4 (by decide),a 5 (by decide)]

theorem testSix : test 3 [0,1,2,3,4,5] six=6 := by decide +kernel

#print axioms testSix
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
