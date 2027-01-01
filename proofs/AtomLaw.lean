import AtomCooperate
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

theorem noUniform :
    Dominates UnitRows pair pair ∧ ∀ w, pair w → ¬Dominates UnitRows (One w) pair := by
  refine ⟨fun _ _ _ _ _ _ _ _ r => r,?_⟩
  intro w p r
  have a := (unitFamily.mp r) left (.inl rfl) mixedLeft
  have b := (unitFamily.mp r) right (.inr rfl) mixedRight
  simp only [One,exists_eq_left,unitLaw] at a b
  have x := (oneMatch mixedLeft).mp a
  have y := (oneMatch mixedRight).mp b
  rcases p with rfl|rfl
  · exact separate.1 y
  exact separate.2 x

def TestsPrinted (Q P : Word → Prop) :=
  ∀ w, P w → Mixed w → ∀ a∈w,
    ¬Agree Q (members w) (Rewire.row (members w) (CoverDAG.printed w a true))
      (Rewire.row (members w) (CoverDAG.printed w a false))

theorem law :
    (CoverDAG.DAGImplies Q P ↔ TestsPrinted Q P) ∧
    (Dominates AllRows Q P ↔ TestsPrinted Q P ∧ (Enabled P → Enabled Q)) := by
  have t : Dominates UnitRows Q P ↔ TestsPrinted Q P := by
    unfold TestsPrinted
    simp only [CoverDAG.printedEq]
    exact allProbes
  rw [CoverDAG.dagLaw,HistoryCover.law,← unitLaw,t]
  exact ⟨Iff.rfl,Iff.rfl⟩

#print axioms noUniform
#print axioms law
end HistoryAtom
end Envelope
