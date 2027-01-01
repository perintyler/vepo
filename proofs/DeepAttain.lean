import DeepRoutes
namespace Envelope
namespace HistoryDeepGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong HistoryDeep
variable {on detour : Bool}

theorem forward (v : Visible x) (l : n≤k) : Route (graph k on) x (x+3*n) n := by
  induction n with
  | zero => exact .self _
  | succ n ih =>
    have h : graph k on (x+3*n) (x+3*(n+1)) := by
      unfold Visible at v
      exact .inl ⟨by omega,by omega,by omega⟩
    exact Rewire.append (ih (by omega)) (.step h (.self _))

theorem sink (v : Visible x) :
    history k on x 2 (if x=0 then left k on else k+1) := by
  refine ⟨v,?_⟩
  have t := forward (on:=on) v (Nat.le_refl k)
  split
  · next h =>
      subst x
      rw [Nat.zero_add] at t
      cases on
      · exact Rewire.append t (.step (.inr (.inl ⟨rfl,rfl⟩))
          (.step (.inr (.inr (.inl ⟨rfl,rfl⟩))) (.self _)))
      exact Rewire.append t (.step (.inr (.inr (.inr (.inr ⟨rfl,rfl,rfl⟩)))) (.self _))
  next e =>
    have : x=1 := by unfold Visible at v;omega
    exact Rewire.append t (.step (.inr (.inr (.inr (.inl ⟨by omega,rfl⟩)))) (.self _))

theorem add (p : table k on x c n) : history k on x c n := by
  obtain ⟨v,⟨rfl,rfl⟩|⟨rfl,rfl⟩⟩ := p
  · exact ⟨v,.self _⟩
  exact sink v

theorem liftSum (p : Sum (table k on) w c n) : Sum (history k on) w c n := by
  induction w generalizing n with
  | nil => exact p
  | cons x w ih =>
    obtain ⟨a,b,u,t,rfl⟩ := p
    exact ⟨_,_,HistoryDeepGraph.add u,ih t,rfl⟩

#print axioms forward
#print axioms sink
#print axioms add
#print axioms liftSum
end HistoryDeepGraph
end Envelope
