import CycleLaw
import SingleWidth
namespace Envelope
namespace HistoryMutual
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp
variable {on detour : Bool}

def denseRow (w : Word) (on : Bool) : Row := fun x c n =>
  menu w on x c n ∨ (x∈w ∧ c∈w ∧ n=toll w)

theorem unitsDense (w : Word) (on : Bool) : UnitRows (members w) (denseRow w on) := by
  refine ⟨fun x t => .inl ((HistoryCover.unit w on).refl _ t),?_⟩
  rintro x y (u|⟨_,_,e⟩)
  · exact (HistoryCover.unit w on).zero _ _ u
  simp [toll] at e

theorem boxed (w : Word) (on : Bool) :
    Bound (members w) (denseRow w on) (center w+2*w.sum+3) := by
  have h := bounds w on
  refine ⟨h.visible,?_⟩
  rintro x y n (u|⟨p,q,_⟩)
  · exact h.row _ _ _ u
  exact ⟨p,h.visible _ q⟩

theorem total (on : Bool) (p : members w x) (q : members w y) :
    Reach (denseRow w on) x y := ⟨_,.inr ⟨p,q,rfl⟩⟩

theorem add (s : Sum (menu w on) v c n) : Sum (denseRow w on) v c n := by
  induction v generalizing n with
  | nil => exact s
  | cons x v ih =>
    obtain ⟨_,_,p,t,rfl⟩ := s
    exact ⟨_,_,.inl p,ih t,rfl⟩

theorem low (s : Sum (denseRow w on) v c n) (l : n<toll w) :
    Sum (menu w on) v c n := by
  induction v generalizing n with
  | nil => exact s
  | cons x v ih =>
    obtain ⟨u,t,p,q,rfl⟩ := s
    exact ⟨_,_,p.resolve_right (fun d => by have := d.2.2;omega),ih q (by omega),rfl⟩

theorem centerSum (s : Sum (denseRow w on) v (center w) n) :
    Sum (menu w on) v (center w) n := by
  induction v generalizing n with
  | nil => exact s
  | cons x v ih =>
    obtain ⟨u,t,r,q,rfl⟩ := s
    exact ⟨_,_,r.resolve_right (fun d => Nat.lt_irrefl _ (middle d.2.1)),ih q,rfl⟩

#print axioms unitsDense
#print axioms boxed
#print axioms total
#print axioms add
#print axioms low
#print axioms centerSum
end HistoryMutual
end Envelope
