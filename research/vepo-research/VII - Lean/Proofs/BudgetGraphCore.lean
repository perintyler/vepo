import DeepPrint
import DeletionLaw
namespace Envelope
namespace HistoryBudgetGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph
variable {on detour : Bool}

theorem ordinary (t : Cuts d k m n Q P) : HistoryJoin.Tests k m n Q P := by
  apply HistoryDeletion.cuts.mp
  intro I X Y B i j a h g r s o q
  exact t _ _ _ _ _ _ a h g r s o (fun _ p => restrict (q _ p))

theorem trigger (t : Cuts d k m n Q P) : Trigger d k Q P := by
  rintro l ⟨w,p,z⟩
  apply Classical.byContradiction
  intro b
  have h := HistoryDeletion.box false true
  have g := HistoryDeletion.box false false
  have a := t _ _ _ _ _ _ (fit l) h g (HistoryDeletion.dag false true)
    (HistoryDeletion.dag false false) (HistoryDeletion.deletion false)
  apply HistoryDeletion.isolated (n:=n) z
  apply a _ w p
  intro v q
  by_cases r : Mixed v
  · exact vacant (fit (Nat.le_refl 2)) (Nat.lt_of_not_ge (fun u => b ⟨v,q,r,u⟩))
  intro E j e s _ _
  exact (HistoryShape.alone (cut h) (cut g) r).mpr (units (Rewire.units ..) (Rewire.units ..)) E j e s

theorem zeroCuts : Cuts d k 0 n Q P ↔ Transfer d k 0 n Q P :=
  ⟨fun h => HistoryHorizon.zero.mpr ⟨HistoryBudgetGraph.ordinary h,trigger h⟩,
    fun t => cutsOf (graphsOf t)⟩

theorem zeroGraphs : Graphs d k 0 n Q P ↔ Transfer d k 0 n Q P :=
  ⟨fun h => zeroCuts.mp (cutsOf h),graphsOf⟩

theorem zeroDecision :
    testZero d k n T S=true ↔ Cuts d k 0 n (listed T) (listed S) := by
  rw [zeroCuts,HistoryHorizon.decision]

#print axioms ordinary
#print axioms trigger
#print axioms zeroCuts
#print axioms zeroGraphs
#print axioms zeroDecision
end HistoryBudgetGraph
end Envelope
