import SolverReject
namespace Envelope
namespace HistorySolver
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryAdd

open HistoryBinary

theorem law (k n : Nat) (T S : List Word) :
    (accept k T S=true ↔ Within k (listed T) (listed S)) ∧
    (miss k T S=none ↔ Within k (listed T) (listed S)) ∧
    Printed k (listed S) (tests k S) ∧
    Limit checkPair (plan (tests k S)) (price k S) ∧
    (Capped k (listed S) n ↔ price k S≤n) := by
  obtain ⟨a,b⟩ := listLaw k S
  refine ⟨acceptLaw,noneLaw,⟨a,HistoryBinary.transfer.mpr (solve b.same)⟩,short _,?_⟩
  simp only [Capped,HistoryBinary.transfer]
  exact anyLibrary b

theorem exampleCost : price 3 [[0,1,2],[0,0,0,1],[0,0,1]]=2 := by
  decide +kernel

theorem exampleGap : accept 2 [[0,0,0,1]] [[0,1,2,3]]=false := by
  decide +kernel

#print axioms law
#print axioms exampleCost
#print axioms exampleGap
end HistorySolver
end Envelope
