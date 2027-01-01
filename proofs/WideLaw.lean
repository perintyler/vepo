import WideAll
namespace Envelope
namespace HistoryWidth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite

theorem fullAgreement : Agree Full I H G ↔ Substitutable I H G := by
  constructor
  · intro h E l u s w o
    have a := h w trivial E l u s id (fun _ _ _ _ e => e) (by simpa)
    simpa using a
  exact fun h _ _ E l u s _ _ o => h E l u s _ o

theorem arbitrary : Dominates AllRows Q Full ↔ ∀ d, 2≤d → Wide Q d := by
  rw [HistoryCover.law,← unitLaw]
  change (Implies Q Full ∧ _) ↔ _
  rw [universal]
  refine ⟨And.left,fun a => ⟨a,fun _ => ?_⟩⟩
  obtain ⟨w,p,t⟩ := a 2 (by decide)
  exact ⟨w,p,Nat.le_trans t (widthLe _)⟩

def Adequate (Q : Policy) :=
  ∀ (I : Nat → Prop) H G B, Bound I H B → Bound I G B → UnitRows I H → UnitRows I G →
    (Agree Q I H G ↔ Pure I H G)

theorem adequate : Adequate Q ↔ ∀ d, 2≤d → Wide Q d := by
  rw [← universal]
  constructor
  · intro a I H G B h g u v r
    exact fullAgreement.mpr ((full h g u v).mpr ((a I H G B h g u v).mp r))
  intro a I H G B h g u v
  rw [← full h g u v,← fullAgreement]
  exact ⟨a I H G B h g u v,fun t w _ => t w trivial⟩

theorem law (Q : Policy) :
    (Adequate Q ↔ ∀ d, 2≤d → Wide Q d) ∧
    (Dominates AllRows Q Full ↔ Adequate Q) ∧
    (CoverDAG.DAGImplies Q Full ↔ Adequate Q) ∧
    (Adequate Q ↔ ∀ d, 2≤d → reply checkPair Q (List.range d)=false) := by
  refine ⟨adequate,arbitrary.trans adequate.symm,?_,?_⟩
  · rw [CoverDAG.dagLaw,← unitLaw]
    exact universal.trans adequate.symm
  rw [adequate]
  exact ⟨fun t d h => (oneProbe h).mpr (t d h),fun t d h => (oneProbe h).mp (t d h)⟩

#print axioms fullAgreement
#print axioms arbitrary
#print axioms adequate
#print axioms law
end HistoryWidth
end Envelope
