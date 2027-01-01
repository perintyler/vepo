import ProbeScore
namespace Envelope
namespace HistoryCertificate
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

def future (B : Nat) (o : Origin) :=
  HistoryLine.line o.original o.selected B (owner o.selected) o.rename

def unary (B : Nat) (o : Origin) : Probe :=
  ⟨o.original,HistorySchedule.rows (future B o) (HistoryLine.ids o.original o.selected B),
    o.original.map (tip B 0)⟩

theorem change (h : Bound (members v) H B) (g : Bound (members v) G B)
    (l : HistoryReplay.Valid S v o) (m : Mixed v) (a : Picks H v c) (b : ¬Picks G v c) :
    ¬Same (Path (future B o) H) (Path (future B o) G) (unary B o).query := by
  have s := HistoryShape.subset l.2.1
  have u := HistoryReplay.over l
  have d := mixedFace l m
  have x := HistoryLine.winner (a:=owner o.selected) (c:=c) h s u d
  have y := HistoryLine.winner (a:=owner o.selected) (c:=c) g s u d
  rw [l.2.2] at x y
  intro t
  apply b
  apply y.mp
  rcases l.2.1 with e|⟨f,q⟩
  · have z := t.2.1 c
    dsimp only [unary] at z
    rw [← e] at z
    exact z.mp (x.mpr a)
  have z := t.2.2 c
  dsimp only [unary,future] at z
  rw [HistoryLine.trim h s u (picked d) q,HistoryLine.trim g s u (picked d) q] at z
  exact z.mp (x.mpr a)

theorem count (l : HistoryReplay.Valid S v o) :
    (unary B o).schedule.length=width o.original := by
  simpa only [unary,HistorySchedule.rows,HistoryLine.ids,HistoryLine.schedule,spare,
    List.length_map,List.length_append,List.length_reverse] using HistoryLine.count l

#print axioms change
#print axioms count
end HistoryCertificate
end Envelope
