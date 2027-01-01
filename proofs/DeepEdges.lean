import DeepTransfer
namespace Envelope
namespace HistoryDeepGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong HistoryDeep
variable {on detour : Bool}

def graph (k : Nat) (on : Bool) : Graph := fun i j =>
  (i%3<2 ∧ i<3*k ∧ j=i+3) ∨ (i=3*k ∧ j=i+3) ∨
  (i=3*k+3 ∧ j=2) ∨ (i=3*k+1 ∧ j=2) ∨ (on=true ∧ i=3*k ∧ j=2)

abbrev history (k : Nat) (on : Bool) := row Visible (graph k on)

theorem box (k : Nat) (on : Bool) : Box Visible (graph k on) (3*k+4) := by
  unfold Box Visible graph
  constructor <;> intros <;> omega

theorem deletion (p : 0<k) :
    CoverDAG.Deletes Visible (graph k true) (graph k false) (3*k) 2 := by
  simp [CoverDAG.Deletes,Visible,graph,or_assoc]
  omega

def rank (k i : Nat) := if i=2 then 3*k+4 else i

theorem grows (t : Route (graph k on) i j n) : rank k i+n≤rank k j := by
  induction t with
  | self => exact Nat.le_refl _
  | @step x y _ _ e _ h =>
    have : rank k x<rank k y := by
      unfold graph at e
      unfold rank
      split <;> split <;> omega
    omega

theorem dag (k : Nat) (on : Bool) : DAG (graph k on) := by
  intro i n t
  have := grows t
  omega

#print axioms box
#print axioms deletion
#print axioms grows
#print axioms dag
end HistoryDeepGraph
end Envelope
