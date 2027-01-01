import AtomRaw
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

def Pass (Q : Word → Prop) (w : Word) (a : Nat) :=
  Agree Q (members w) (CoverDAG.history w a true) (CoverDAG.history w a false)

theorem emitted (m : Mixed w) (p : a∈w) : Pass Q w a ↔ ¬∃ u, Q u ∧ Matches u w := by
  rw [Pass,CoverDAG.detect m p,witness]

theorem reflexive (m : Mixed w) : Matches w w :=
  ⟨w,.inl rfl,m,id,by simp [Ratio]⟩

theorem fails (m : Mixed w) (p : a∈w) (t : P w) : ¬Pass P w a :=
  fun e => (emitted m p).mp e ⟨w,t,reflexive m⟩

theorem target (m : Mixed w) :
    Covers Q (One w) ↔ ∃ u, Q u ∧ Matches u w := by
  rw [rawLaw]
  exact ⟨fun a => a w rfl m,fun e v t _ => (show v=w from t).symm ▸ e⟩

theorem probe (m : Mixed w) (p : a∈w) :
    Dominates UnitRows Q (One w) ↔ ¬Pass Q w a := by
  rw [unitLaw,target m,emitted m p]
  exact Classical.not_not.symm

theorem allProbes : Dominates UnitRows Q P ↔
    ∀ w, P w → Mixed w → ∀ a∈w, ¬Pass Q w a := by
  rw [unitLaw,rawLaw]
  constructor
  · exact fun r w p m a t e => (emitted m t).mp e (r w p m)
  intro r w p m
  have u := r _ p m
  obtain ⟨a,t,_⟩ := show Mixed w from m
  exact Classical.byContradiction fun z => u a t ((emitted m t).mpr z)

#print axioms emitted
#print axioms fails
#print axioms probe
#print axioms allProbes
end HistoryAtom
end Envelope
