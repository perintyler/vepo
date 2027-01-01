import LineOrder
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open CoverDAG
variable {o : Origin}

def next (o : Origin) (v : Word) :=
  line o.original o.selected (ceiling v) (owner o.selected) o.rename
def query (o : Origin) (v : Word) := o.original.map (tip (ceiling v) 0)
def active (o : Origin) (v : Word) := o.selected.map (tip (ceiling v) 0)
def schedule (o : Origin) (v : Word) :=
  rows (next o v) (ids o.original o.selected (ceiling v))
noncomputable def observed (o : Origin) (v : Word) (on : Bool) :=
  if o.selected=o.original then query o v
  else maxima (Path (next o v) (old v on)) (query o v)

theorem arm (h : Valid S v o) (m : Mixed v) (on : Bool) :
    observed o v on=active o v := by
  unfold observed
  split
  · next e => simp [query,active,e]
  · next e =>
    obtain ⟨f,p⟩ := h.2.1.resolve_left e
    exact trim (oldBound v on) (subset h.2.1) (HistoryReplay.over h)
      (picked (mixedFace h m)) p

theorem picks (h : Valid S v o) (m : Mixed v) (on : Bool) :
    Picks (Path (next o v) (old v on)) (observed o v on) (center v) ↔ on=true := by
  rw [arm h m,next,active,winner (oldBound v on) (subset h.2.1)
    (HistoryReplay.over h) (mixedFace h m),h.2.2]
  cases on with
  | false => exact ⟨fun ⟨_,_,q⟩ => (after m q).elim,by simp⟩
  | true => exact ⟨fun _ => rfl,fun _ => ⟨HistoryShape.two m,_,before m⟩⟩

theorem change (h : Valid S v o) (m : Mixed v) :
    ¬Same (Path (next o v) (old v true)) (Path (next o v) (old v false)) (query o v) := by
  intro s
  have a := (picks h m true).mpr rfl
  apply Bool.false_ne_true
  apply (picks h m false).mp
  by_cases t : o.selected=o.original
  · simp only [observed,t,ite_true] at a ⊢
    exact (s.2.1 _).mp a
  simp only [observed,ite_eq_right t] at a ⊢
  exact (s.2.2 _).mp a

#print axioms arm
#print axioms picks
#print axioms change
end HistoryLine
end Envelope
