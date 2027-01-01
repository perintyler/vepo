import SolverList
namespace Envelope
namespace HistorySolver
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryAdd

def miss (k : Nat) (T S : List Word) :=
  (tests k S).find? fun v => !(T.any fun u => supplies u v)

theorem noneLaw : miss k T S=none ↔ Within k (listed T) (listed S) := by
  rw [← acceptLaw,miss,List.find?_eq_none,accept,List.all_eq_true]
  simp

def owner (w : Word) := w.headD 0

theorem picked (m : Mixed w) : owner w∈w := by
  cases w with
  | nil => simp [Mixed] at m
  | cons => simp [owner]

open CoverDAG Rewire

theorem reject (p : miss k T S=some v) :
    let E := printed v (owner v) true
    let F := printed v (owner v) false
    let I := members v
    Fits k I ∧ Box I E (ceiling v) ∧ Box I F (ceiling v) ∧ DAG E ∧ DAG F ∧
    Deletes I E F (source v (owner v)) (center v) ∧
    Leaves.ReachEq I (Rewire.row I E) (Rewire.row I F) ∧
    Agree (listed T) I (Rewire.row I E) (Rewire.row I F) ∧
    ¬Agree (listed S) I (Rewire.row I E) (Rewire.row I F) := by
  have t := (listLaw k S).1 v (List.mem_of_find?_eq_some p)
  have r := List.find?_some p
  have a := picked t.1
  obtain ⟨b,c,d,e,g,h,s⟩ := CoverDAG.result t.1 a (listed T)
  have q := (CoverDAG.result t.1 a (listed S)).2.2.2.2.2.2
  refine ⟨HistoryInterface.capLaw.mpr t.2.1,b,c,d,e,g,h,s.mpr ?_,?_⟩
  · intro l
    obtain ⟨w,j,z⟩ := HistoryAtom.witness.mp l
    have x : T.any (fun u => supplies u v)=true :=
      List.any_eq_true.mpr ⟨_,j,(suppliesLaw t.1).mpr z⟩
    simp [x] at r
  intro y
  exact q.mp y (HistoryAtom.witness.mpr (subsetTarget t))

#print axioms noneLaw
#print axioms reject
end HistorySolver
end Envelope
