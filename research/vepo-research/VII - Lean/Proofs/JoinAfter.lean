import JoinPaths
namespace Envelope
namespace HistoryJoin
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open Leaves
variable {U : Extension}

def AtMost (k : Nat) (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E → Prune.Narrow E k →
    ∀ f, Named w f → Over (Vis I E) (w.map f) → Same (Path E H) (Path E G) (w.map f)

theorem raise (l : n≤k) (t : AtMost k I H G w) : AtMost n I H G w :=
  fun E a b c d => t E a b c fun _ p => Nat.le_trans (d _ p) l

theorem again (t : AtMost k I H G w) (a : Legal I E) (h : Separate I H E)
    (g : Separate I G E) (p : Prune.Narrow E k) :
    AtMost k (Vis I E) (Path E H) (Path E G) w := by
  intro U u b c d f r o
  have q : Over (Vis I (combine E U)) (w.map f) := by
    intro i y
    rcases o i y with (v|v)|v
    · exact .inl v
    · exact .inr (.inl v)
    exact .inr (.inr v)
  have z := t _ (legal a u b) (sep h b) (sep g c) (narrow b p d) f r q
  rwa [paths a b,paths a c] at z

theorem face (l : 1≤k) (h : Bound I H B) (g : Bound I G B) (t : AtMost k I H G w)
    (a : Legal I E) (s : Separate I H E) (r : Separate I G E) (p : Prune.Narrow E k)
    (j : Face w v) (m : Mixed v) :
    HistoryBoth.Winners (Vis I E) (Path E H) (Path E G) v := by
  obtain ⟨_,d⟩ := a.1
  exact HistoryBoth.extract (room h d) (room g d) (raise l (again t a s r p)) j m

#print axioms raise
#print axioms again
#print axioms face
end HistoryJoin
end Envelope
