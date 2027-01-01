import WideLaw
namespace Envelope
namespace HistoryWidth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite

theorem widthProbe (t : 2≤d) (p : a∈List.range d) :
    Pass Q (List.range d) a ↔ ¬Wide Q d := by
  have h : Wide Q d ↔ ¬Pass Q (List.range d) a := by
    rw [← HistoryAtom.probe (byRange t) p]
    exact ⟨fun u => only.mpr (fun _ => u),fun u => only.mp u t⟩
  rw [h]
  exact Classical.not_not.symm

theorem gap (t : 2≤d) (p : a∈List.range d) (r : ¬Wide Q d) :
    let w := List.range d
    let E := CoverDAG.printed w a true
    let F := CoverDAG.printed w a false
    let I := members w
    let H := Rewire.row I E
    let G := Rewire.row I F
    Rewire.DAG E ∧ Rewire.DAG F ∧
    CoverDAG.Deletes I E F (CoverDAG.source w a) (HistoryCover.center w) ∧
    Leaves.ReachEq I H G ∧ Agree Q I H G ∧ ¬Substitutable I H G := by
  obtain ⟨_,_,b,c,x,y,_⟩ := CoverDAG.result (byRange t) p Q
  refine ⟨b,c,x,y,?_,?_⟩
  · rw [CoverDAG.printedEq,CoverDAG.printedEq]
    exact (widthProbe t p).mpr r
  rw [CoverDAG.printedEq,CoverDAG.printedEq,← fullAgreement]
  exact fails (byRange t) p trivial

#print axioms widthProbe
#print axioms gap
end HistoryWidth
end Envelope
