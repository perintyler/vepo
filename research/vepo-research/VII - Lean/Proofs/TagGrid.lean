import TagUnique
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem frontGrid (ha : a≤1) (hb : b≤1) : i∈slots (front p q a b) ↔
    i∈grid (2-a) p ∨ i∈grid (2*p+4-a-b) q := by
  simp only [front,block,slotAppend,zeroSlot,(stripLaw _).2,gridLaw,
    false_or,false_and,exists_false,or_false,List.length_append,(stripLaw _).1,
    show ∀ k, (pad k).length=k by simp [pad]]
  constructor
  · rintro (⟨j,h,e⟩|⟨j,⟨k,h,e⟩,y⟩) <;> omega
  rintro (h|h)
  · exact Or.inl ⟨i-(2-a),by omega,by omega⟩
  exact Or.inr ⟨i-(2-a+2*p),⟨i-(2*p+4-a-b),by omega,by omega⟩,by omega⟩

theorem backGrid : i∈slots (back r f) ↔ i∈grid f r := by
  rw [back,←List.append_assoc,paddedSlot]
  simp only [(stripLaw _).2,gridLaw]
  constructor
  · rintro ⟨j,h,e⟩;omega
  intro h
  exact ⟨i-f,by omega,by omega⟩

theorem gridCount (e : ∀ i, i∈slots w ↔ i∈grid a n) : w.count true=n := by
  rw [←slotSize]
  exact (cardinal (slotUnique w) (gridSize a n).2 e).trans (gridSize _ _).1

theorem emptyCount (e : ∀ i, i∉slots w) : w.count true=0 := by
  rw [←slotSize]
  exact cardinal (slotUnique w) (List.nodup_nil (α:=Nat)) (by simp [e])

theorem frontCount (p q a b : Nat) : (front p q a b).count true=p+q := by
  have e (n : Nat) : (strip n).count true=n := gridCount (stripLaw _).2
  have y (n : Nat) : (pad n).count true=0 := emptyCount fun i => zeroSlot i _
  simp [front,block,y,e]

theorem backCount (r f : Nat) : (back r f).count true=r := gridCount (fun _ => backGrid)

#print axioms frontGrid
end Tags
end EndTrim
