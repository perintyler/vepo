import DeepEdges
namespace Envelope
namespace HistoryDeepGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong HistoryDeep
variable {on detour : Bool}

def left (k : Nat) (on : Bool) := if on then k+1 else k+2
abbrev table (k : Nat) (on : Bool) := fork (left k on) (k+1)

theorem stop (p : Route (graph k on) 2 y n) : y=2 ∧ n=0 := by
  cases p with
  | self => exact ⟨rfl,rfl⟩
  | step e _ => unfold graph at e;omega

theorem branch (p : Route (graph k on) x y n) (e : y≠2) : y=x+3*n := by
  induction p with
  | self => omega
  | @step x z y n h r ih =>
    unfold graph at h
    have b := ih e
    have l : z≠2 := by
      intro u
      subst z
      exact e (stop r).1
    omega

theorem toSink (p : Route (graph k on) x y n) (e : y=2) (b : x≠2) :
    x+3*n=3*k+6 ∨ x+3*n=3*k+4 ∨ (on=true ∧ x+3*n=3*k+3) := by
  induction p with
  | self => contradiction
  | @step x z y n h r ih =>
    unfold graph at h
    by_cases t : z=2
    · subst z
      have := stop r
      cases on <;> simp at h ⊢ <;> omega
    have := ih e t
    cases on <;> simp at h this ⊢ <;> omega

theorem floor (p : history k on x 2 n) :
    (if x=0 then left k on else k+1)≤n := by
  obtain ⟨v,t⟩ := p
  unfold Visible at v
  have := toSink t rfl (by omega)
  unfold left
  cases on <;> simp at this ⊢ <;> first | omega | split <;> omega

#print axioms stop
#print axioms branch
#print axioms toSink
#print axioms floor
end HistoryDeepGraph
end Envelope
