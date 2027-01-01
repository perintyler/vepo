import AddPrice
namespace Envelope
namespace HistoryAdd
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryRefine

def Rest (P Q : Policy) : Policy :=
  fun v => Q v ∧ ∀ u, P u → ¬Matches u v

def Ordered (P Q : Policy) := ∀ u, P u → ∀ v, Q v → ¬Matches v u

theorem remove : Equivalent (Join P (Rest P Q)) (Join P Q) := by
  constructor
  · refine joinRule.mpr ⟨includeAll fun _ p => .inl p,unitLaw.mpr (rawLaw.mpr ?_)⟩
    intro v q m
    by_cases t : ∃ u, P u ∧ Matches u v
    · obtain ⟨u,p,r⟩ := t
      exact ⟨u,.inl p,r⟩
    exact ⟨v,.inr ⟨q,fun u p r => t ⟨u,p,r⟩⟩,reflexive m⟩
  exact includeAll fun _ t => t.imp_right And.left

theorem costEq (e : Equivalent P Q) : Budget P n ↔ Budget Q n := by
  have r : ∀ R, Implies R P ↔ Implies R Q := fun _ =>
    ⟨fun a => compose a e.1,fun a => compose a e.2⟩
  simp only [Budget,Correct,r]

theorem residualCost (a : Ordered P Q) :
    Budget (Join P Q) n ↔ ∃ i j, Budget P i ∧ Budget (Rest P Q) j ∧ i+j≤n := by
  rw [← costEq remove]
  exact add (fun _ p _ q => ⟨q.2 _ p,a _ p _ q.1⟩)

theorem residualFinite : Testable (Join P Q) ↔ Testable P ∧ Testable (Rest P Q) := by
  rw [← finiteJoin]
  simp only [finiteBudget,costEq (remove (P:=P) (Q:=Q))]

#print axioms remove
#print axioms costEq
#print axioms residualCost
#print axioms residualFinite
end HistoryAdd
end Envelope
