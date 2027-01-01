import ReplayWire
namespace Envelope
namespace HistoryReplay
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps

variable {o : Origin}

noncomputable def chosen (o : Origin) (v : Word) (on : Bool) :=
  let q := o.original.map (name o v)
  if o.selected=o.original then q else maxima (Path (future o v) (old v on)) q

theorem arm (h : Valid S v o) (m : Mixed v) (on : Bool) :
    chosen o v on=o.selected.map (name o v) := by
  unfold chosen
  dsimp only
  split
  · next e => rw [e]
  · next e =>
    obtain ⟨f,t⟩ := h.2.1.resolve_left e
    exact trim (bound o v on) (by unfold startAt;omega) (subset h.2.1) (over h)
      (picked (mixedFace h m)) t

theorem changes (h : Valid S v o) (m : Mixed v) (on : Bool) :
    Picks (Path (future o v) (old v on)) (chosen o v on) (center v) ↔ on=true := by
  rw [arm h m,observe h m]

theorem separates (h : Valid S v o) (m : Mixed v) :
    ¬Same (Path (future o v) (old v true)) (Path (future o v) (old v false))
      (o.original.map (name o v)) := by
  intro s
  have a := (changes h m true).mpr rfl
  apply Bool.false_ne_true
  apply (changes h m false).mp
  by_cases t : o.selected=o.original
  · simp only [chosen,t,ite_true] at a ⊢
    exact (s.2.1 _).mp a
  simp only [chosen,ite_eq_right t] at a ⊢
  exact (s.2.2 _).mp a

#print axioms arm
#print axioms changes
#print axioms separates
end HistoryReplay
end Envelope
