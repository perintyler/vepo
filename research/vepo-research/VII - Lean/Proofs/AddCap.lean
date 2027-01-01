import AddRest
namespace Envelope
namespace HistoryAdd
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryRefine

open HistoryBinary

def Extra (k : Nat) (P : Policy) := Rest (Main k P) (Residual k P)

def Capped (k : Nat) (P : Policy) (n : Nat) :=
  ∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
    Decision k P test A ∧ Limit test A n

theorem split : Ordered (Main k P) (Residual k P) := by
  intro u p v q m
  have e := p.1.2
  have b := q.2.2
  have := supportLe m
  omega

theorem law (k n : Nat) (P : Policy) :
    Capped k P n ↔ ∃ i j, Budget (Main k P) i ∧ Budget (Extra k P) j ∧ i+j≤n := by
  simp only [Capped,HistoryBinary.transfer]
  exact (costEq reduceLaw).symm.trans (residualCost split)

theorem possible (k : Nat) (P : Policy) :
    Possible k P ↔ Testable (Main k P) ∧ Testable (Extra k P) := by
  rw [atCap,finiteBudget]
  have e : Testable (Targets k P) ↔ Testable (Reduced k P) := by
    simp only [finiteBudget,costEq (reduceLaw (P:=P) (k:=k))]
  exact finiteBudget.symm.trans (e.trans residualFinite)

theorem summed (s : Basis (Main k P) S) (t : Basis (Extra k P) T) :
    Capped k P n ↔ S.length+T.length≤n := by
  rw [law]
  simp only [bound s,bound t]
  exact ⟨fun ⟨_,_,a,b,c⟩ => by omega,fun h =>
    ⟨_,_,Nat.le_refl _,Nat.le_refl _,h⟩⟩

#print axioms split
#print axioms law
#print axioms possible
#print axioms summed
end HistoryAdd
end Envelope
