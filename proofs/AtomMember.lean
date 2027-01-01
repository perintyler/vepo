import AtomProbe
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

theorem oneMatch (m : Mixed w) : Covers (One u) (One w) ↔ Matches u w := by
  rw [target m]
  simp [One]

theorem single (m : Mixed w) :
    Dominates UnitRows Q (One w) ↔
      ∃ u, Q u ∧ Dominates UnitRows (One u) (One w) := by
  simp only [unitLaw,target m,One,exists_eq_left]

theorem sameMixed (m : Mixed w) :
    Dominates AllRows Q (One w) ↔ Dominates UnitRows Q (One w) := by
  rw [HistoryCover.law,unitLaw]
  refine ⟨And.left,fun t => ⟨t,fun _ => ?_⟩⟩
  obtain ⟨u,p,h⟩ := (target m).mp t
  exact ⟨u,p,HistoryShape.two (hasMixed h)⟩

theorem oneEnabled : Enabled (One w) ↔ 2≤w.length := by simp [Enabled,One]

theorem trivialUnit (s : ¬Mixed w) : Dominates UnitRows Q (One w) := by
  rw [unitLaw,rawLaw]
  intro v h m
  exact (s ((show v=w from h) ▸ m)).elim

theorem singleGeneral (l : 2≤w.length) :
    Dominates AllRows Q (One w) ↔
      ∃ u, Q u ∧ Dominates AllRows (One u) (One w) := by
  by_cases h : Mixed w
  · simp only [sameMixed h]
    exact single h
  have e : ∀ R, Dominates AllRows R (One w) ↔ Enabled R := by
    intro R
    rw [HistoryCover.law,oneEnabled]
    exact ⟨fun t => t.2 l,fun t => ⟨unitLaw.mp (trivialUnit h),fun _ => t⟩⟩
  simp only [e,oneEnabled]
  rfl

#print axioms oneMatch
#print axioms single
#print axioms sameMixed
#print axioms singleGeneral
end HistoryAtom
end Envelope
