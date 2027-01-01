import TagCopies
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem rowUnique : (row ms d p q r v m).Nodup := by
  apply List.Pairwise.map _ _ (List.Pairwise.filter _ (separateBits _))
  intro a b h e
  exact h (by simpa using e)

theorem copiesUnique (t : 4≤d) : (copies ms d p q r v).Nodup := by
  apply separateFlat _ (separateBits _) (fun _ => rowUnique)
  intro i j w a b
  obtain ⟨l,h,rfl⟩ := rowMem.mp a
  obtain ⟨l',y,e⟩ := rowMem.mp b
  exact (uniqueOutput t h y e.symm).2.2

noncomputable def expanded (ms : Word) (d p q r : Nat) :=
  (outputs ms d d d).flatMap (copies ms d p q r)

theorem expandedUnique (t : 4≤d) : (expanded ms d p q r).Nodup := by
  apply separateFlat _ (unique ..) (fun _ => copiesUnique t)
  intro i j w a b
  obtain ⟨l,m,h,rfl⟩ := copiesMem.mp a
  obtain ⟨l',m',y,e⟩ := copiesMem.mp b
  exact (uniqueOutput t h y e.symm).1

theorem expandedLaw (t : 4≤d) :
    w∈expanded ms d p q r ↔ w∈texts (query ms d p q r) d := by
  rw [expanded,List.mem_flatMap,textLaw]
  constructor
  · rintro ⟨v,_,y⟩
    obtain ⟨l,m,h,rfl⟩ := copiesMem.mp y
    exact paste t (by rw [(fitCut t h).1];exact h)
  intro h
  obtain ⟨l,v,m,rfl,y⟩ := cut t h
  exact ⟨old v,(fitCut t y).2,copiesMem.mpr ⟨l,m,y,by rw [bodyLaw]⟩⟩

#print axioms expandedLaw
end Tags
end EndTrim
