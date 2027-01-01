import AddCap
namespace Envelope
namespace HistoryAdd
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryRefine

theorem empty (m : ∀ v, P v → Mixed v) : Budget P 0 ↔ ∀ v, ¬P v := by
  constructor
  · intro h v p
    obtain ⟨S,l,_,b⟩ := generated.mp h
    have r : S=[] := List.length_eq_zero_iff.mp (by omega)
    obtain ⟨u,c,_⟩ := rawLaw.mp (unitLaw.mp b.same.1) _ p (m _ p)
    simp [listed,r] at c
  intro h
  have e : listed []=P := by funext w;simp [listed,h]
  have b : Basis P [] := by
    refine ⟨?_,by simp⟩
    rw [e]
    exact ⟨includeAll fun _ p => p,includeAll fun _ p => p⟩
  exact (bound b).mpr (Nat.le_refl _)

theorem noExtra (s : Basis (Main k P) S) :
    Capped k P S.length ↔ ∀ v, Residual k P v → ∃ u, Main k P u ∧ Matches u v := by
  have m : ∀ v, Extra k P v → Mixed v := fun _ t => t.1.2.1
  rw [law]
  constructor
  · rintro ⟨i,j,a,b,c⟩ v q
    have := (bound s).mp a
    obtain rfl : j=0 := by omega
    exact Classical.byContradiction fun h =>
      (empty m).mp b v ⟨q,fun u p t => h ⟨u,p,t⟩⟩
  intro h
  refine ⟨_,0,(bound s).mpr (Nat.le_refl _),(empty m).mpr ?_,Nat.le_refl _⟩
  intro v q
  obtain ⟨u,p,t⟩ := h v q.1
  exact q.2 u p t

#print axioms empty
#print axioms noExtra
end HistoryAdd
end Envelope
