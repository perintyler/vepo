import OldReason
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

variable {on : Bool} {f F : Nat → Nat}

def Mark (w : Word) (a b : Nat) := a∈w ∧ b∈w ∧ a≠b

def toll (w : Word) := w.length*base w+1

def link (w : Word) (a b : Nat) (on : Bool) : Row := fun x c n =>
  menu w on x c n ∨ (x=a ∧ c=b ∧ n=toll w)

theorem unit (w : Word) (a b : Nat) (on : Bool) : UnitRows (members w) (link w a b on) := by
  refine ⟨fun x t => .inl ((HistoryCover.unit w on).refl _ t),?_⟩
  rintro x y (u|⟨_,_,e⟩)
  · exact (HistoryCover.unit w on).zero _ _ u
  simp [toll] at e

theorem bound (p : Mark w a b) (on : Bool) :
    Bound (members w) (link w a b on) (center w+2*w.sum+3) := by
  have h := bounds w on
  refine ⟨h.visible,?_⟩
  rintro x y n (u|⟨rfl,rfl,_⟩)
  · exact h.row _ _ _ u
  exact ⟨p.1,h.visible _ p.2.1⟩

theorem add (s : Sum (menu w on) v c n) : Sum (link w a b on) v c n := by
  induction v generalizing n with
  | nil => exact s
  | cons x v ih =>
    obtain ⟨_,_,p,t,rfl⟩ := s
    exact ⟨_,_,.inl p,ih t,rfl⟩

theorem low (s : Sum (link w a b on) v c n) (l : n<toll w) :
    Sum (menu w on) v c n := by
  induction v generalizing n with
  | nil => exact s
  | cons x v ih =>
    obtain ⟨u,t,p,q,rfl⟩ := s
    exact ⟨_,_,p.resolve_right (fun d => by have := d.2.2;omega),ih q (by omega),rfl⟩

#print axioms unit
#print axioms bound
#print axioms add
#print axioms low
end HistoryDirect
end Envelope
