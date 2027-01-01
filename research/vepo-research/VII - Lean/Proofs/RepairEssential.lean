import RepairMinimum
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

def essential (fs : List (Feature X)) (p : X → Prop) (xs : List X) :=
  ∀ us x vs, xs=us++x::vs →
    onRows (addRows p (us++vs)) fs<onRows (addRows p xs) fs

theorem essentialLaw : essential fs p xs ↔ greedy fs p xs := by
  constructor
  · induction xs generalizing p with
    | nil => exact fun _ => trivial
    | cons x xs ih =>
      intro e
      constructor
      · have h : onRows (addRows p xs) fs<onRows (insertRow (addRows p xs) x) fs := by
          have a := e [] x xs rfl
          have b : addRows p (x::xs)=insertRow (addRows p xs) x := by
            funext z;simp only [addRows,insertRow,List.mem_cons];grind
          rw [b] at a
          exact a
        have := upper (addRows p xs) x fs
        obtain ⟨f,m,v,k⟩ := (raises (p:=addRows p xs) (x:=x) (fs:=fs)).mp (by omega)
        exact ⟨f,m,fun _ a => v _ (Or.inl a),k⟩
      apply ih
      rintro us y vs rfl
      rw [← next,← next]
      exact e (x::us) y vs rfl
  intro g us x vs w
  have e := (budget p xs fs).2.mpr g
  have u := (budget p (us++vs) fs).1
  have l : xs.length=(us++vs).length+1 := by simp [w,Nat.add_assoc]
  omega

#print axioms essentialLaw
end Repair
end Schedule
end Shared
