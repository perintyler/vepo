import LeastTrade
namespace Envelope
namespace HistoryLeast
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver

open CoverDAG Rewire

def Example (Q P : Policy) (v : Word) :=
  let E := printed v (owner v) true
  let F := printed v (owner v) false
  let I := members v
  Box I E (ceiling v) ∧ Box I F (ceiling v) ∧ DAG E ∧ DAG F ∧
  Deletes I E F (source v (owner v)) (center v) ∧
  Leaves.ReachEq I (Rewire.row I E) (Rewire.row I F) ∧
  Agree Q I (Rewire.row I E) (Rewire.row I F) ∧
  ¬Agree P I (Rewire.row I E) (Rewire.row I F)

theorem exampleOf (p : Miss Q P v) : Example Q P v := by
  have a := picked p.1.1
  obtain ⟨b,c,d,e,g,h,s⟩ := CoverDAG.result p.1.1 a Q
  have q := (CoverDAG.result p.1.1 a P).2.2.2.2.2.2
  exact ⟨b,c,d,e,g,h,s.mpr (fun t => p.2 (HistoryAtom.witness.mp t)),
    fun y => q.mp y (HistoryAtom.witness.mpr (subsetTarget p.1))⟩

theorem atLength (p : shortest k T S=some v) :
    Fits k (members v) ∧ Example (listed T) (listed S) v :=
  ⟨HistoryInterface.capLaw.mpr (leastLength p).2.1,exampleOf (leastLength p).1⟩

theorem law (p : narrowest T S=some v) :
    2≤width v ∧ Example (listed T) (listed S) v ∧
    ∀ k, (Fits k (members v) ↔ width v≤k) ∧
      (Within k (listed T) (listed S) ↔ k<width v) ∧
      (Graphs k (listed T) (listed S) ↔ k<width v) := by
  have t := (gapLaw.mp (List.minOn?_mem p)).2
  refine ⟨mixedLaw.mpr t.1.1,exampleOf t,fun k =>
    ⟨HistoryInterface.capLaw,threshold p k,?_⟩⟩
  rw [← threshold p k]
  exact ⟨fun r => HistoryInterface.lift (fromCuts (cutsOf r)),graphsOf⟩

#print axioms exampleOf
#print axioms atLength
#print axioms law
end HistoryLeast
end Envelope
