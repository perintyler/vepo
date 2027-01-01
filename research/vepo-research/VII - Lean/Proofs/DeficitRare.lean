import DeficitWorst
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Deficit

variable {xs : List X}

def rare (x : X) (z : X × Bool) := z.2=false ∨ z.1=x
def gate (b : Bool) := b

theorem bothWays (x : X) : (∀ y, ∃ b, rare x (y,b)) ∧ (∀ b, ∃ y, rare x (y,b)) :=
  ⟨fun _ => ⟨false,Or.inl rfl⟩,fun _ => ⟨x,Or.inr rfl⟩⟩

theorem gatePrice : rank [test gate]=1 := by
  apply (full (fs:=[test gate])).mpr
  refine ⟨fun p => ?_,trivial⟩
  obtain ⟨_,n,_⟩ := nonzero p (show test gate true≠0 by decide)
  cases n

theorem rarePrice (x y : X) :
    onRows (sectionAt (rare x) y) [test gate]=if y=x then 1 else 0 := by
  by_cases e : y=x
  · subst y
    rw [ite_eq_left rfl,← gatePrice,restrictLaw]
    exact fun _ _ v b => v b (Or.inr rfl)
  rw [ite_eq_right e]
  let t := Subtype (sectionAt (rare x) y)
  have l : along (fun v : t => v.val) (test gate)=(fun _ => 0) := by
    funext v
    have u : v.val=false := v.property.resolve_right e
    simp [along,u,test,bit,gate]
  unfold onRows
  rw [show imageCols (fun v : t => v.val) [test gate]=[along (fun v : t => v.val) (test gate)] from rfl,
    l,unchanged.mpr Span.zero]
  exact full.mpr trivial

theorem extraGate (r : X × Bool → Prop) (h : r (x,false)) :
    bonus r [test gate]=1 := by
  unfold bonus
  rw [ite_eq_right]
  intro p
  obtain ⟨a,m,n⟩ := nonzero (p x) (show ones (Subtype (sectionAt r x)) ⟨false,h⟩≠0 by change (1 : Rat)≠0;decide)
  obtain ⟨_,l,rfl⟩ := List.mem_map.mp m
  obtain rfl := List.mem_singleton.mp l
  exact n rfl

#print axioms rarePrice
#print axioms extraGate
end Deficit
end Schedule
end Shared
