import RepairFamily
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

variable {bits : List (S → Bool)} {r s : X × S → Prop} {ts : List (X → Bool)} {groups : List (Group X S)}

def affordable (r s : X × S → Prop) (bits : List (S → Bool)) (k : Nat) :=
  ∃ zs, allowed s zs ∧ zs.length≤k ∧ noLoss (addRows r zs) bits

theorem globalPrice :
    affordable r s bits k ↔ noLoss (unionRows r s) bits ∧
      ∀ groups : List (Group X S), groups.map Prod.fst=bits → valid groups →
        gap r (groups.flatMap outputs)≤k := by
  unfold affordable
  simp only [← familyLaw]
  rw [simultaneous (directedGroups X bits)]
  apply and_congr_right
  intro _
  constructor
  · exact fun h _ m v => h _ ⟨_,m,v,rfl⟩
  rintro h _ ⟨_,m,v,rfl⟩
  exact h _ m v

theorem finitePrice (d : xs.Nodup) (c : ∀ x, x∈xs) (l : bits≠[]) :
    affordable r s bits k ↔ noLoss (unionRows r s) bits ∧ worst r xs bits≤k := by
  rw [globalPrice]
  apply and_congr_right
  intro _
  obtain ⟨m,v,_,e⟩ := realizeWorst r d c l
  exact ⟨fun h => by rw [← e];exact h _ m v,
    fun h _ n _ => Nat.le_trans (worstLaw d c n).1 h⟩

theorem oneRepair (d : xs.Nodup) (c : ∀ x, x∈xs) (l : bits≠[]) {zs : List (X × S)} :
    noLoss (addRows r zs) bits ↔
      separates (addRows r zs) ((witness xs bits).flatMap outputs) := by
  obtain ⟨m,v,_,e⟩ := realizeWorst r d c l
  rw [← familyLaw]
  refine transfer (directedGroups _ _) (p:=r) ⟨⟨_,m,v,rfl⟩,?_⟩ (fun _ a => Or.inl a)
  rintro _ ⟨_,n,_,rfl⟩
  rw [e]
  exact (worstLaw d c n).1

#print axioms globalPrice
#print axioms finitePrice
#print axioms oneRepair
end Repair
end Schedule
end Shared
