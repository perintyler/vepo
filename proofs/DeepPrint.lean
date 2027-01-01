import DeepCut
namespace Envelope
namespace HistoryDeepGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong HistoryDeep
variable {on detour : Bool}

def emit (k : Nat) (on : Bool) : List (Nat × Nat) :=
  ((List.range (3*k)).filter fun i => decide (i%3<2)).map (fun i => (i,i+3)) ++
  [(3*k,3*k+3),(3*k+3,2),(3*k+1,2)] ++
  if on then [(3*k,2)] else []

theorem emitLaw : (i,j)∈emit k on ↔ graph k on i j := by
  cases on <;> simp [emit,graph] <;> grind

theorem witness (d : Nat) :
    Box Visible (graph (d+1) true) (3*d+7) ∧ Box Visible (graph (d+1) false) (3*d+7) ∧
    DAG (graph (d+1) true) ∧ DAG (graph (d+1) false) ∧
    CoverDAG.Deletes Visible (graph (d+1) true) (graph (d+1) false) (3*(d+1)) 2 ∧
    (∀ m w, Limited d m Visible (history (d+1) true) (history (d+1) false) w) ∧
    (∀ n, 2≤n → ∀ w, Mixed w →
      ¬AtMost n Visible (history (d+1) true) (history (d+1) false) w) := by
  rw [show 3*d+7=3*(d+1)+4 by omega]
  exact ⟨box ..,box ..,dag _ true,dag _ false,deletion (by omega),
    fun _ _ => HistoryDeepGraph.hidden (by omega),
    fun _ l _ t => HistoryDeepGraph.changed _ t l⟩

#print axioms emitLaw
#print axioms witness
end HistoryDeepGraph
end Envelope
