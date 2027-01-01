import CopyHall
namespace CutModel
namespace Transport
open Allocation

theorem equalMass (vs : List Nat) (s t : Volume) (x : Bits)
    (h : ∀ i∈vs, s i=t i) : mass s x vs=mass t x vs := by
  induction vs with
  | nil => rfl
  | cons i vs ih =>
    rw [mass,mass,h i (by simp),ih (fun _ g => h _ (by simp [g]))]

theorem payMass (vs : List Nat) (s : Volume) (x : Bits) (i : Nat) (a : Int)
    (n : vs.Nodup) (m : i∈vs) :
    mass (debit s i a) x vs=mass s x vs-part (x i) a := by
  induction vs with
  | nil => simp at m
  | cons j vs ih =>
    obtain ⟨c,d⟩ := List.nodup_cons.mp n
    rw [mass,mass]
    rcases List.mem_cons.mp m with rfl|f
    · have z := equalMass vs (debit s i a) s x (by
        intro k t
        have h : k≠i := by rintro rfl;exact c t
        simp [debit,h])
      rw [z]
      cases x i <;> simp [debit,part] <;> omega
    have h : j≠i := by rintro rfl;exact c f
    rw [ih d f]
    simp only [debit,h,ite_false]
    omega

theorem unit (vs : List Nat) (s : Volume) (i : Nat) (n : vs.Nodup) (m : i∈vs) :
    mass s (fun k => decide (k=i)) vs=s i := by
  induction vs with
  | nil => simp at m
  | cons j vs ih =>
    obtain ⟨c,d⟩ := List.nodup_cons.mp n
    rcases List.mem_cons.mp m with rfl|f
    · have z : mass s (fun k => decide (k=i)) vs=0 := by
        clear d ih n m
        induction vs with
        | nil => rfl
        | cons j v sub =>
          simp at c
          simp [mass,part,Ne.symm c.1,sub c.2]
      simp [mass,part,z]
    have h : j≠i := by rintro rfl;exact c f
    simp [mass,part,ih d f,h]

#print axioms payMass
end Transport
end CutModel
