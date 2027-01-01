import WindowFree
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n : Nat}

theorem hitZero : hits xs A=0 ↔ ∀ x∈xs, ¬A x := by
  simp [hits,List.filter_eq_nil_iff]

theorem exactBase (h : hits xs A=avoid xs A F is) :
    ∀ x∈xs, A x → ∀ i∈is, ¬F i x := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have b := firstBound (xs:=xs) (A:=A) (F:=F) (is:=is)
    unfold avoid at h b
    rw [step,step x xs (fun y => A y ∧ ∀ j∈is, ¬F j y)] at h
    rw [List.forall_mem_cons]
    by_cases p : A x
    · rw [ite_eq_left p] at h
      split at h
      · rename_i u
        exact ⟨fun _ => u.2,ih (by unfold avoid;omega)⟩
      omega
    simp [p] at h
    exact ⟨fun a => False.elim (p a),ih h⟩

theorem layerEmpty : layer xs A F is n=0 ↔
    ∀ js∈picks n is, weight xs A F js=0 := by
  unfold layer
  generalize picks n is=ys
  induction ys with
  | nil => simp
  | cons js ys ih =>
    have a := (hitBounds xs (fun x => A x ∧ ∀ i∈js,F i x)).1
    change 0≤weight xs A F js at a
    have b : 0≤(ys.map (weight xs A F)).sum := by
      clear ih
      induction ys with
      | nil => exact Int.le_refl _
      | cons z zs h =>
        rw [List.map_cons,List.sum_cons]
        exact Int.add_nonneg (hitBounds ..).1 h
    rw [List.map_cons,List.sum_cons,List.forall_mem_cons,←ih]
    omega

#print axioms layerEmpty
end Layers
end EndTrim
