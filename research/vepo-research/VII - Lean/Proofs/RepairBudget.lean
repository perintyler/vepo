import RepairFresh
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

def addRows (p : X → Prop) (xs : List X) (x : X) := p x ∨ x∈xs
def unionRows (p q : X → Prop) (x : X) := p x ∨ q x
def allowed (q : X → Prop) (xs : List X) := ∀ x∈xs, q x

def greedy (fs : List (Feature X)) (p : X → Prop) : List X → Prop
  | [] => True
  | x::xs => fresh fs p x ∧ greedy fs (insertRow p x) xs

theorem empty (p : X → Prop) : addRows p []=p := by funext x;simp [addRows]

theorem next (p : X → Prop) (x : X) (xs : List X) :
    addRows p (x::xs)=addRows (insertRow p x) xs := by
  funext y;simp [addRows,insertRow,or_assoc]

theorem budget (p : X → Prop) (xs : List X) (fs : List (Feature X)) :
    onRows (addRows p xs) fs ≤ onRows p fs+xs.length ∧
    (onRows (addRows p xs) fs=onRows p fs+xs.length ↔ greedy fs p xs) := by
  induction xs generalizing p with
  | nil => simp [empty,greedy]
  | cons x xs ih =>
    obtain ⟨l,r⟩ := ih (insertRow p x)
    have := upper p x fs
    rw [next,List.length_cons,greedy,← raises,← r]
    omega

theorem unused (m : greedy fs p xs) : xs.Nodup ∧ ∀ x∈xs, ¬p x := by
  induction xs generalizing p with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨d,h⟩ := ih m.2
    refine ⟨List.nodup_cons.mpr ⟨fun v => h x v (Or.inr rfl),d⟩,?_⟩
    intro y n u
    rcases List.mem_cons.mp n with rfl|w
    · obtain ⟨_,_,v,k⟩ := m.1
      exact k (v _ u)
    exact h _ w (Or.inl u)

#print axioms budget
#print axioms unused
end Repair
end Schedule
end Shared
