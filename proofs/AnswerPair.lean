import AnswerLate
namespace Envelope
namespace HistoryAnswer
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe HistoryCertificate AuditWalk
variable {es gs : Edges} {s t : Outcome}
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem fresh (h : HistoryCertificate.run m n T S=some (p,r)) :
    Late p.bound r := by
  unfold HistoryCertificate.run at h
  split at h
  · split at h
    · unfold HistoryCertificate.zero at h
      split at h
      · obtain ⟨w,_,d⟩ := Option.map_eq_some_iff.mp h
        cases d
        exact original _ _
      exact basic h
    split at h
    · obtain ⟨_,_,e⟩ := Option.bind_eq_some_iff.mp h
      exact projected e
    exact basic h
  split at h
  · obtain ⟨⟨d,w⟩,_,e⟩ := Option.map_eq_some_iff.mp h
    cases d
    · cases e;exact original _ _
    cases e;exact pad _
  split at h
  · exact basic h
  obtain ⟨_,_,e⟩ := Option.bind_eq_some_iff.mp h
  exact projected e

def reports (b : HistoryCertificate.Bundle) : Report × Report :=
  (play b.1.high b.2,play b.1.low b.2)

def run (k m n : Nat) (T S : List Word) :=
  (HistoryCertificate.atCap k m n T S).map reports

theorem absent :
    run k m n T S=none ↔ HistoryJoin.Tests k m n (listed T) (listed S) := by
  rw [run,← HistoryDeletion.cuts,← HistoryCertificate.empty]
  simp

theorem sound {a b : Report} (t : run k m n T S=some (a,b)) :
    ids a≠ids b ∧ ∃ p r, HistoryCertificate.atCap k m n T S=some (p,r) ∧
      Late p.bound r ∧ a=play p.high r ∧ b=play p.low r := by
  obtain ⟨⟨p,r⟩,h,e⟩ := Option.map_eq_some_iff.mp t
  have d := fresh (Option.filter_eq_some_iff.mp h).1
  obtain ⟨_,z,q,_⟩ := HistoryCertificate.found h
  cases e
  exact ⟨distinguish z q.2.1 d,p,r,h,d,rfl,rfl⟩

#print axioms fresh
#print axioms absent
#print axioms sound
end HistoryAnswer
end Envelope
