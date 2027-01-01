import LocalMaximum
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

variable {bits : List (S → Bool)} {r s : X × S → Prop} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Local
variable {A B : X → List (Feature S)} {zs : List (X × S)}

def readyOnly (z : Nat × Bool) := z.2=true

theorem vanishing : ¬separates (fun _ : Bool => False) [test gate] := by
  intro p
  have a := p (test gate) (.feature List.mem_cons_self) (fun _ m => False.elim m) true
  change (1 : Rat)=0 at a
  contradiction

theorem dispersed :
    ¬∃ k, ∀ groups : List (Group Nat Bool), groups.map Prod.fst=[gate] → valid groups →
      gap (fun _ => False) (groups.flatMap outputs)≤k := by
  rw [bounded (by simp)]
  rintro ⟨xs,d,h⟩
  have e : ∃ n, n∉xs := by
    suffices ∃ n, ∀ m∈xs, m<n by
      obtain ⟨n,v⟩ := this
      exact ⟨n,fun t => Nat.lt_irrefl _ (v n t)⟩
    clear h d
    induction xs with
    | nil => exact ⟨0,by simp⟩
    | cons x xs ih =>
      obtain ⟨k,u⟩ := ih
      refine ⟨max x k+1,?_⟩
      intro m v
      rcases List.mem_cons.mp v with rfl|t
      · omega
      have := u m t
      omega
  obtain ⟨x,w⟩ := e
  exact vanishing (h x w)

theorem spanned (x : Nat) : separates (sectionAt readyOnly x) [test gate] := by
  intro f p v b
  cases b
  · apply Classical.byContradiction
    intro m
    obtain ⟨_,l,n⟩ := nonzero p m
    obtain rfl := List.mem_singleton.mp l
    exact n rfl
  exact v _ rfl

theorem onePair (k : Nat) :
    affordable readyOnly (fun _ => True) [gate] k ↔ 1≤k := by
  have n : ¬Span [test gate] (ones Bool) := by
    intro p
    obtain ⟨_,l,m⟩ := nonzero p (show ones Bool false≠0 by decide)
    obtain rfl := List.mem_singleton.mp l
    exact m rfl
  have a : toll readyOnly [test gate]=1 := by
    apply surcharge.mpr
    refine ⟨inferInstance,n,?_⟩
    intro x
    have e : ones (Subtype (sectionAt readyOnly x))=along Subtype.val (test gate) := by
      funext b
      have w : b.val=true := b.property
      simp [along,test,w,gate,bit,ones]
    rw [e]
    exact .feature List.mem_cons_self
  have v : noLoss (unionRows readyOnly (fun _ => True)) [gate] :=
    fun _ _ _ => (restrictLaw _ _).mpr (fun _ _ h z => h z (Or.inr trivial))
  rw [exactCost (xs:=[]) (by simp) (by simp) (fun x _ => spanned x),and_iff_right v]
  change 0+toll readyOnly [test gate]≤k ↔ _
  rw [a,Nat.zero_add]

#print axioms dispersed
#print axioms onePair
end Local
end Repair
end Schedule
end Shared
