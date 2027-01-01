import BridgePrint
import RegimeOrder
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

def chain (detour on : Bool) : Graph := fun i j =>
  (i=0 ∧ j=2) ∨ (i=3 ∧ j=1) ∨ (detour=true ∧ ((i=2 ∧ j=4) ∨ (i=4 ∧ j=3))) ∨
    (on=true ∧ i=2 ∧ j=3)

abbrev path (detour on : Bool) := row Visible (chain detour on)

theorem box (detour on : Bool) : Box Visible (chain detour on) 5 := by
  unfold Box Visible chain
  constructor <;> intros <;> omega

theorem deletion (detour : Bool) :
    CoverDAG.Deletes Visible (chain detour true) (chain detour false) 2 3 := by
  simp [CoverDAG.Deletes,Visible,chain,or_assoc]

def rank (i : Nat) := if i=1 then 5 else if i=3 then 4 else if i=4 then 3 else i

theorem grows (t : Route (chain detour on) i j n) : rank i+n≤rank j := by
  induction t with
  | self => exact Nat.le_refl _
  | @step x y _ _ e _ h =>
    have : rank x<rank y := by
      rcases e with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨_,⟨rfl,rfl⟩|⟨rfl,rfl⟩⟩|⟨_,rfl,rfl⟩ <;> decide
    omega

theorem dag (detour on : Bool) : DAG (chain detour on) := by
  intro i n t
  have := grows t
  omega

#print axioms box
#print axioms deletion
#print axioms grows
#print axioms dag
end HistoryDeletion
end Envelope
