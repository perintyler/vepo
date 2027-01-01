import HallDebit
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

def served (is : List I) (R : I → X → Prop) (need : I → Int) (xs : List X) :=
  ∃ pick : X → Option I, ∀ i∈is,
    need i≤add xs (fun x => bit (R i x ∧ pick x=some i))

theorem allocate (d : is.Nodup) (p : xs.Nodup) (h : ok is R need xs) :
    served is R need xs := by
  induction xs generalizing need with
  | nil =>
    refine ⟨fun _ => none,?_⟩
    intro i m
    have a := h (fun j => j=i)
    rw [singleton d m] at a
    exact a
  | cons x xs ih =>
    obtain ⟨e,p⟩ := List.nodup_cons.mp p
    by_cases v : ok is R need xs
    · obtain ⟨pick,q⟩ := ih p v
      refine ⟨pick,?_⟩
      intro i m
      rw [add]
      exact Int.le_trans (q i m) (Int.le_add_of_nonneg_left (by unfold bit;split <;> decide))
    obtain ⟨i,m,r,t⟩ := pivot h v
    obtain ⟨pick,q⟩ := ih p (next d h m t)
    let g := fun z => if z=x then some i else pick z
    refine ⟨g,?_⟩
    intro j l
    have u : add xs (fun z => bit (R j z ∧ g z=some j))=
        add xs (fun z => bit (R j z ∧ pick z=some j)) := by
      apply addExt
      intro z n
      simp [g,show z≠x by rintro rfl;contradiction]
    have w := q j l
    rw [add,u]
    have b : bit (R j x ∧ g x=some j)=bit (j=i) := by
      by_cases y : j=i
      · subst j;simp [g,r]
      simp [g,y,Ne.symm y]
    rw [b]
    unfold debit at w
    omega

#print axioms allocate
end Hall
end Occupancy
