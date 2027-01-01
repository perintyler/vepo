import DoubleChild
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

theorem shape (p : Pair m i j) (r : Reach (graph m a i j) x y)
    (u : x ∈ allFive m j) (v : y ∈ allFive m j) :
    x=y ∨ (x=top m ∧ y=j) := by
  obtain ⟨n,h⟩ := r
  have e (z) (w : z ∈ allFive m j) : vis m z ∨ z=top m := by
    simp [allFive,twin] at w
    unfold Pair at p;unfold vis N;omega
  rcases e _ u with t|rfl
  · exact .inl (disjoint p t h (e _ v)).symm
  rcases (node p).mp h with ⟨rfl,_⟩|⟨k,d,_⟩
  · exact .inl rfl
  rcases e _ v with g|rfl
  · have z : y=i ∨ y=j := d.imp (fun f => visibleOnly f g) (fun f => visibleOnly f g)
    simp [allFive,twin] at v
    unfold Pair at p;omega
  exact .inl rfl

theorem surviving (p : Pair m i j) (u : y ∈ allFive m j) :
    (∀ x ∈ allFive m j, x≠y → ¬ Reach (graph m a i j) x y) ↔ y≠j := by
  constructor
  · rintro h rfl
    have o : vis m y := by unfold vis N;unfold Pair at p;omega
    exact h (top m) (by simp [allFive]) (by unfold top vis N at *;omega)
      ⟨_,.step rfl (List.mem_cons_of_mem _ List.mem_cons_self) (.old ((unit m a).refl _ o))⟩
  intro h x b z t
  exact h ((shape p t b u).resolve_left z).2

theorem maximal (p : Pair m i j) (a : Nat) :
    maxima (graph m a i j) (allFive m j) = three m := by
  have d : maxima (graph m a i j) (allFive m j) =
      (allFive m j).eraseDups.filter (fun y => decide (y≠j)) := by
    apply List.filter_congr
    intro y u
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,surviving p (List.mem_eraseDups.mp u)]
  rw [d]
  unfold Pair at p
  have h : 0 < twin m ∧ twin m < top m ∧ j<twin m := by unfold twin top N;omega
  simp [three,allFive,List.eraseDups_cons,show j≠0 by omega,show twin m≠0 by omega,
    show top m≠0 by omega,show top m≠twin m by omega,show j≠twin m by omega,
    show j≠top m by omega,show twin m≠j by omega,show top m≠j by omega,show 0≠j by omega]

#print axioms maximal
end DoubleQuery
end Envelope
