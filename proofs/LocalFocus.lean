import LocalRepair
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

noncomputable def focus (A B : X → List (Feature S)) (x y : X) :=
  if y=x then B y else A y

theorem zeroGap : gap p fs=0 ↔ separates p fs := by
  rw [← restrictLaw]
  have t : onRows p fs≤rank fs := neverMore _ _
  unfold gap
  omega

theorem focusCost (d : xs.Nodup) (m : x∈xs) :
    cost r (focus A B x) xs+gap (sectionAt r x) (A x)=
      cost r A xs+gap (sectionAt r x) (B x) := by
  induction xs with
  | nil => cases m
  | cons y ys ih =>
    obtain ⟨u,v⟩ := List.nodup_cons.mp d
    rcases List.mem_cons.mp m with rfl|n
    · have e : cost r (focus A B x) ys=cost r A ys := by
        unfold cost
        congr 1
        apply List.map_congr_left
        intro z l
        have w : z≠x := fun j => u (j ▸ l)
        simp [focus,w]
      unfold cost at *
      simp only [List.map_cons,List.sum_cons,show focus A B x x=B x by simp [focus],e]
      omega
    have e := ih v n
    have h : y≠x := fun j => u (j.symm ▸ n)
    unfold cost at *
    simp only [List.map_cons,List.sum_cons,show focus A B x y=A y by simp [focus,h]]
    omega

theorem extendSupport (d : xs.Nodup) (p : supported r A xs) (x : X) :
    ∃ ys, ys.Nodup ∧ supported r (focus A B x) ys ∧
      cost r (focus A B x) ys+gap (sectionAt r x) (A x)=
        cost r A xs+gap (sectionAt r x) (B x) := by
  by_cases n : x∈xs
  · refine ⟨xs,d,?_,focusCost d n⟩
    intro y h
    have j : y≠x := fun e => h (e.symm ▸ n)
    simpa [focus,j] using p _ h
  have u := List.nodup_cons.mpr ⟨n,d⟩
  refine ⟨_,u,?_,?_⟩
  · intro y m
    simp only [List.mem_cons,not_or] at m
    simpa [focus,m.1] using p _ m.2
  rw [focusCost u List.mem_cons_self]
  unfold cost
  rw [List.map_cons,List.sum_cons,zeroGap.mpr (p x n),Nat.zero_add]

#print axioms extendSupport
end Local
end Repair
end Schedule
end Shared
