import BinaryCap
namespace Envelope
namespace HistoryBinary
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

open Transcript

def Decision (k : Nat) (P : Policy) (test : X → Word → Prop) (A : Tree X Bool Bool) :=
  ∀ Q, readout (reply test Q) A=true ↔ Within k Q P

def Possible (k : Nat) (P : Policy) :=
  ∃ (X : Type) (test : X → Word → Prop) (A : Tree X Bool Bool), Decision k P test A

def Printed (k : Nat) (P : Policy) (S : List Word) :=
  Part S (Targets k P) ∧ Decision k P checkPair (plan S)

theorem transfer {A : Tree X Bool Bool} :
    Decision k P test A ↔ Correct test (Targets k P) A := by
  have r : ∀ Q, Within k Q P ↔ Implies Q (Targets k P) :=
    fun _ => exactLaw.trans capTarget.symm
  simp only [Decision,Correct,r]

theorem atCap : Possible k P ↔ Testable (Targets k P) := by
  simp only [Possible,Testable,transfer]

theorem fromPrinted (p : Printed k P S) : Possible k P :=
  ⟨_,_,_,p.2⟩

theorem printed : Possible k P ↔ ∃ S, Printed k P S := by
  constructor
  · intro p
    obtain ⟨S,t,b⟩ := finiteGen.mpr (byAnyTree.mp (atCap.mp p))
    exact ⟨S,t,transfer.mpr (solve b.same)⟩
  exact fun ⟨_,p⟩ => fromPrinted p

theorem price {A : Tree X Bool Bool} (d : Decision k P test A) :
    ∃ S, Printed k P S ∧ S.length≤(trace (reply test (Targets k P)) A).length := by
  obtain ⟨S,l,p,e⟩ := extract (positivePath (transfer.mp d))
  exact ⟨S,⟨p,transfer.mpr (solve e)⟩,l⟩

theorem fits (t : Printed k P S) (p : w∈S) : Mixed w ∧ Fits k (members w) :=
  ⟨(t.1 w p).1,HistoryInterface.capLaw.mpr (t.1 w p).2.1⟩

#print axioms transfer
#print axioms atCap
#print axioms printed
#print axioms price
#print axioms fits
end HistoryBinary
end Envelope
