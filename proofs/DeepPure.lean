import DeepAttain
namespace Envelope
namespace HistoryDeepGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong HistoryDeep
variable {on detour : Bool}

theorem uniqueSite (m : Mixed w) (p : Sum (history k on) w c n) : c=2 := by
  apply Classical.byContradiction
  intro z
  obtain ⟨x,u,y,v,e⟩ := m
  obtain ⟨_,a,r⟩ := Copies.common p x u
  obtain ⟨_,b,t⟩ := Copies.common p y v
  have := branch r z
  have := branch t z
  unfold Visible at a b
  omega

theorem reduce (p : Sum (history k on) w 2 n) :
    ∃ m, Sum (table k on) w 2 m ∧ m≤n := by
  induction w generalizing n with
  | nil => exact ⟨_,p,Nat.le_refl _⟩
  | cons x w ih =>
    obtain ⟨a,b,q,t,rfl⟩ := p
    obtain ⟨m,h,l⟩ := ih t
    exact ⟨_,⟨_,m,⟨q.1,.inr ⟨rfl,rfl⟩⟩,h,rfl⟩,Nat.add_le_add (HistoryDeepGraph.floor q) l⟩

theorem best (m : Mixed w) (p : Best (table k on) w c n) :
    Best (history k on) w c n := by
  have h := liftSum p.1
  refine ⟨h,?_⟩
  intro i j t
  have u := uniqueSite m t
  subst i
  obtain ⟨a,b,l⟩ := HistoryDeepGraph.reduce t
  have := p.2 _ _ b
  unfold Before at *
  omega

theorem unit (k : Nat) (on : Bool) : UnitRows Visible (table k on) := by
  apply HistoryDeep.unit
  · unfold left;split <;> omega
  omega

theorem pure (k : Nat) (on : Bool) : Pure Visible (table k on) (history k on) := by
  intro w o l
  by_cases m : Mixed w
  · intro c n
    refine ⟨best m,fun r => ?_⟩
    have z := uniqueSite m r.1
    subst c
    obtain ⟨_,s,_⟩ := HistoryDeepGraph.reduce r.1
    obtain ⟨_,_,h⟩ := attain s
    obtain ⟨rfl,rfl⟩ := unique r (best m h)
    exact h
  exact HistoryInterface.constant (HistoryDeepGraph.unit ..) (Rewire.units ..) o (by omega) m

#print axioms uniqueSite
#print axioms reduce
#print axioms best
#print axioms unit
#print axioms pure
end HistoryDeepGraph
end Envelope
