import HallPivot
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

theorem singleton (h : is.Nodup) (m : i∈is) (need : I → Int) :
    mass is (fun j => j=i) need=need i := by
  induction is with
  | nil => cases m
  | cons j js ih =>
    obtain ⟨d,a⟩ := List.nodup_cons.mp h
    change (if j=i then need j else 0)+mass js (fun k => k=i) need=need i
    by_cases e : j=i
    · subst j
      have y : mass js (fun k => k=i) need=add js (fun _ => 0) := by
        apply addExt
        intro k u
        simp [show k≠i by rintro rfl;contradiction]
      simp [y,constant]
    rw [ih a ((List.mem_cons.mp m).resolve_left (Ne.symm e))]
    simp [e]

noncomputable def debit (need : I → Int) (i j : I) :=
  need j-bit (j=i)

theorem reduced (h : is.Nodup) (m : i∈is) (s : I → Prop) (need : I → Int) :
    mass is s (debit need i)=mass is s need-bit (s i) := by
  have t := singleton h m (fun j => bit (s j))
  rw [← t]
  unfold mass
  rw [← addSub]
  apply addExt
  intro j _
  by_cases e : j=i
  · subst j;by_cases q : s i <;> simp [q,debit,bit]
  simp [debit,bit,e]

theorem next (d : is.Nodup) (h : ok is R need (x::xs))
    (m : i∈is) (a : ∀ s, short is R need xs s → s i) :
    ok is R (debit need i) xs := by
  intro s
  rw [reduced d m]
  by_cases b : short is R need xs s
  · have := gap h s
    rw [bit,ite_eq_left (a s b)]
    omega
  unfold short at b
  unfold bit
  split <;> omega

#print axioms next
end Hall
end Occupancy
