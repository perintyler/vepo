import GraphDistances
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def mask (ms : Word) (q i : Nat) := place q (2*i) (2*q-2*i) (standard ms)

def size (ms : Word) (q : Nat) := 6*q+2*ms.length

theorem maskSize (h : i≤q) : (mask ms q i).length=size ms q := by
  have := maskLength (standardLaw ms)
  simp only [mask,place,List.length_append,pad,List.length_replicate,size]
  omega

theorem maskLaw (h : i≤q) : atShift ms q i w ↔ Below w (mask ms q i) := by
  constructor
  · intro z
    obtain ⟨d,v,t,y,b⟩ := instanceMask z
    rw [show d=0 by omega] at y
    rw [only y] at b
    exact b
  simp only [mask,place,belowSplit,onlyZero]
  rintro ⟨_,_,rfl,⟨_,v,rfl,rfl,b⟩,rfl⟩
  exact ⟨0,v,by omega,realize (standardLaw _) b,by rw [show 2*(2*q)=4*q by omega]⟩

theorem member (h : atShift ms q 0 w) : w∈fullList ms q := by
  rw [fullList,outputs,textLaw,padded]
  exact ⟨0,2*q,by omega,by omega,by simpa [atShift] using h⟩

#print axioms maskLaw
end Window
end Layers
end EndTrim
