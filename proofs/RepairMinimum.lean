import RepairBudget
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

def enough (fs : List (Feature X)) (p q : X → Prop) (xs : List X) :=
  onRows (addRows p xs) fs=onRows (unionRows p q) fs

noncomputable def need (fs : List (Feature X)) (p q : X → Prop) :=
  onRows (unionRows p q) fs-onRows p fs

theorem minimal (v : enough fs p q xs) :
    need fs p q≤xs.length ∧ (xs.length=need fs p q ↔ greedy fs p xs) := by
  have u := (rows (q:=unionRows p q) (p:=p) (fun _ m => Or.inl m) fs).1
  obtain ⟨l,r⟩ := budget p xs fs
  unfold need
  unfold enough at v
  rw [← r]
  omega

theorem saturate (fs : List (Feature X)) (p q : X → Prop) :
    ∃ xs, allowed q xs ∧ greedy fs p xs ∧ enough fs p q xs := by
  generalize e : need fs p q=k
  induction k generalizing p with
  | zero =>
    have u := (rows (q:=unionRows p q) (p:=p) (fun _ m => Or.inl m) fs).1
    refine ⟨[],by simp [allowed],trivial,?_⟩
    unfold enough
    rw [empty]
    unfold need at e
    omega
  | succ k ih =>
    unfold need at e
    obtain ⟨x,w,v⟩ := improve (q:=unionRows p q) (p:=p) (fs:=fs)
      (fun _ m => Or.inl m) (by omega)
    have t : q x := w.resolve_left (fun a => by
      obtain ⟨_,_,h,l⟩ := v
      exact l (h _ a))
    have u : unionRows (insertRow p x) q=unionRows p q := by
      funext y;simp only [unionRows,insertRow];grind
    have l : need fs (insertRow p x) q=k := by
      unfold need
      rw [u,raises.mpr v];omega
    obtain ⟨xs,a,g,b⟩ := ih _ l
    refine ⟨x::xs,?_,⟨v,g⟩,?_⟩
    · intro y m
      rcases List.mem_cons.mp m with rfl|s
      · exact t
      exact a _ s
    unfold enough at *
    rw [next,b,u]

#print axioms minimal
#print axioms saturate
end Repair
end Schedule
end Shared
