import TagAdd
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem leftCount (x y z : Prop) (h : 0<q) :
    hits (allWords (2*p+2*q+4)) (enabled p q x y z)=total p q x y z := by
  have e (a b : Nat) (ha : a≤1) (hb : b≤1) :
      (front p q a b).length=2*p+2*q+4 := frontSize ha hb
  have A := e 0 0 (by decide) (by decide)
  have B := e 0 1 (by decide) (by decide)
  have C := e 1 0 (by decide) (by decide)
  have D := e 1 1 (by decide) (by decide)
  rw [addEnabled,maskHits A,maskHits B,maskHits C,maskHits D,
    pairHits A B,pairHits C D,pairHits B C,pairHits A D,pairHits A C,
    rowPair (by decide),rowPair (by decide),middlePair,outerPair,columnPair (by decide)]
  have b : (2:Int)^q=2^(q-1)*2 := by
    rw [←Int.pow_succ,show (q-1).succ=q by omega]
  simp only [frontCount,Int.natCast_pow,total,high,mid,low,unit]
  grind

#print axioms leftCount
end Tags
end EndTrim
