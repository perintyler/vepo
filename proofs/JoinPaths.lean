import JoinCore
namespace Envelope
namespace HistoryJoin
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open Leaves
variable {U : Extension}

theorem room (h : Bound I H B) (d : ∀ i, E.fresh i → i<k) :
    Bound (Vis I E) (Path E H) (B+k) := by
  constructor
  · rintro i (p|p)
    · have := h.visible _ p;omega
    have := d _ p;omega
  intro i j n q
  induction q with
  | old q =>
    obtain ⟨t,u⟩ := h.row _ _ _ q
    exact ⟨.inl t,by omega⟩
  | self p => exact ⟨.inr p,by have := d _ p;omega⟩
  | step p _ _ ih => exact ⟨.inr p,ih.2⟩

theorem includeFirst (t : Path E H i c n) : Path (combine E U) H i c n := by
  induction t with
  | old q => exact .old q
  | self p => exact .self (.inl p)
  | step p b _ ih => exact .step (.inl p) (by rw [left p];exact b) ih

theorem flatten (s : Separate (Vis I E) (Path E H) U) (q : Path U (Path E H) i c n) :
    Path (combine E U) H i c n := by
  induction q with
  | old q => exact includeFirst q
  | self p => exact .self (.inr p)
  | step p b _ ih => exact .step (.inr p) (by rw [right s p];exact b) ih

theorem expand (a : Legal I E) (s : Separate (Vis I E) (Path E H) U)
    (q : Path (combine E U) H i c n) : Path U (Path E H) i c n := by
  obtain ⟨_,_,g⟩ := a
  induction q with
  | old q => exact .old (.old q)
  | self p => exact p.elim (fun t => .old (.self t)) Path.self
  | step p b _ ih =>
    rcases p with t|t
    · rw [left t] at b
      have v := (g _ t _ b).imp_right And.left
      exact .old (.step t b ((fromOld s v).mp ih))
    rw [right s t] at b
    exact .step t b ih

theorem paths (a : Legal I E) (s : Separate (Vis I E) (Path E H) U) :
    Path (combine E U) H=Path U (Path E H) := by
  funext i c n
  exact propext ⟨expand a s,flatten s⟩

#print axioms room
#print axioms includeFirst
#print axioms flatten
#print axioms expand
#print axioms paths
end HistoryJoin
end Envelope
