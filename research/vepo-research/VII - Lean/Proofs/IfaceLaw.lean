import IfaceMiss
namespace Envelope
namespace HistoryInterface
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

theorem skewLe (p : Skew w) : width w≤2 := by
  exact Nat.le_of_not_lt (fun t => narrow ⟨w,p,t⟩)

theorem notFinite (t : 2≤k) : ¬Testable (Limited k) := by
  intro h
  obtain ⟨B,s⟩ := byAnyTree.mp h
  exact unbounded ⟨B,fun w p => s w (Nat.le_trans (skewLe p) t)⟩

def FiniteFull (k : Nat) :=
  ∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
    ∀ Q, Transcript.readout (reply test Q) A=true ↔ Within k Q Full

theorem finiteFull : FiniteFull k ↔ k<2 := by
  constructor
  · rintro ⟨X,test,A,h⟩
    exact Nat.lt_of_not_ge fun t => notFinite t ⟨X,test,A,fun Q => (h Q).trans fullTest⟩
  intro h
  exact ⟨Word,checkPair,.stop true,fun _ => ⟨fun _ => noPair h,fun _ => rfl⟩⟩

theorem law (k : Nat) (Q P : Policy) :
    (Within k Q P ↔ Implies Q (Targets k P)) ∧
    (Within k Q P ↔ Graphs k Q P) ∧
    (Within k Q P ↔ Cuts k Q P) ∧
    (Within k Q P ↔ ∀ v, Miss Q P v → k<width v) ∧
    (Within k Q Full ↔ Implies Q (Limited k)) ∧
    (FiniteFull k ↔ k<2) :=
  ⟨exactLaw.trans capTarget.symm,⟨graphsOf,fun h => lift (fromCuts (cutsOf h))⟩,
    ⟨fun h => cutsOf (graphsOf h),fun h => lift (fromCuts h)⟩,bySize,fullTest,finiteFull⟩

#print axioms notFinite
#print axioms finiteFull
#print axioms law
end HistoryInterface
end Envelope
