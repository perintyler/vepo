import RelativeMiss
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}

open Conflicts

theorem necessary (h : Criterion m A (oracle m) ps 1) (b : ps.length≤k) :
    Feasible m A k := by
  let xs := (PrivateQuery.labels m).filter (fun i => decide (0<hits i ps))
  have mem (i) : i ∈ xs ↔ Scalar.privateID m i ∧ 0<hits i ps := by
    simp [xs,PrivateQuery.listed,Scalar.privateID]
  have u : Miss (omitted m xs) ps := by
    intro i p
    have t := p.2
    have := p.1
    rw [mem] at t
    exact Nat.eq_zero_of_not_pos (fun c => t ⟨p.1,c⟩)
  have d : xs.Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range'
  have s : Classes.Inside m xs := fun _ p => ((mem _).mp p).1
  have z : Compatible A (omitted m xs) := h _ (fun _ p => p.1)
    (Nat.le_trans (atMost _ _ _) (by rw [zeroRows u];omega))
  have p (i j) (a : i ∈ xs) (b : j ∈ xs) : Private m (extend m xs i j) := by
    rintro x (v|rfl|rfl)
    · exact v.1
    · exact s _ a
    exact s _ b
  have live : Live m (relation m A xs) (double m A xs) xs ps := by
    refine ⟨fun _ a => ((mem _).mp a).2,?_,?_⟩
    · rintro i a j t ⟨e,w⟩
      apply Nat.lt_of_not_ge
      intro l
      exact w (h _ (p i j a t) (Nat.le_trans (atMost _ _ _)
        (Nat.le_trans (plusTwo u (s _ a) (s _ t) e) l)))
    intro i a t
    apply Nat.lt_of_not_ge
    intro l
    exact t (h _ (p i i a a) (Nat.le_trans (atMost _ _ _) (by rw [plusOne u];exact l)))
  obtain ⟨n,f,l⟩ := compress d live
  refine ⟨?_,xs,d,s,z,n,f,Nat.le_trans l b⟩
  intro i a
  have v : Private m (fun j => j=i) := by rintro _ rfl;exact a
  obtain ⟨y,r⟩ := h _ v (by rw [costZero (by unfold Constant;grind)];omega)
  exact ⟨y,r i rfl⟩

#print axioms necessary
end Hyperedge
end Envelope
