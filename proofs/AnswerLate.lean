import AnswerMerge
namespace Envelope
namespace HistoryAnswer
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe HistoryCertificate AuditWalk
variable {es gs : Edges} {s t : Outcome}
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem original (B : Nat) (w : Word) : Late B (HistoryProbe.original w) :=
  fun _ _ t => (List.not_mem_nil t).elim

theorem pad (w : Word) : Late 5 (padded w) := by
  intro i v t
  obtain ⟨x,h,rfl,_⟩ := List.mem_map.mp t
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp h
  omega

theorem score (w : Word) : Late 5 (HistoryProbe.binary w) := by
  intro i v t
  obtain ⟨x,h,rfl,_⟩ := List.mem_map.mp t
  rcases HistoryProbe.ids.mp h with u|⟨j,_,rfl⟩
  · exact Nat.le_trans (Nat.le_add_right _ _) u.1
  unfold tip HistoryProbe.start
  omega

theorem line (t : HistoryReplay.Valid S v o) : Late B (HistoryCertificate.unary B o) := by
  intro i u a
  obtain ⟨x,h,rfl,_⟩ := List.mem_map.mp a
  obtain ⟨j,_,rfl⟩ := (HistoryLine.listedIDs (a:=owner o.selected) (F:=o.rename)
    (HistoryShape.subset t.2.1)).mp h
  unfold tip;omega

theorem basic (e : HistoryCertificate.basic detour S=some (p,r)) : Late p.bound r := by
  obtain ⟨w,_,d⟩ := Option.map_eq_some_iff.mp e
  cases d
  cases detour
  · exact pad w
  exact score w

theorem projected {f : Word → HistoryArtifact.Packet}
    (e : HistoryCertificate.projected S f v=some (p,r)) : Late p.bound r := by
  obtain ⟨u,h,d⟩ := Option.map_eq_some_iff.mp e
  cases d
  exact line (HistoryReplay.sound h)

#print axioms original
#print axioms pad
#print axioms score
#print axioms line
#print axioms basic
#print axioms projected
end HistoryAnswer
end Envelope
