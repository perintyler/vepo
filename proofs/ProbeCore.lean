import ArtifactLaw
namespace Envelope
namespace HistoryProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact
variable {on detour : Bool}

structure Probe where
  pattern : Word
  schedule : Rows
  query : Word
  deriving Repr

def Shows (n : Nat) (ids : Word) (H G : Row) (r : Probe) :=
  let I := members ids
  Ready ids r.schedule ∧ ∃ (E : Extension) (f : Nat → Nat),
    (∀ i v, (i,v)∈r.schedule ↔ E.fresh i ∧ E.parents i=v) ∧
    Legal I E ∧ Separate I H E ∧ Separate I G E ∧ Prune.Narrow E n ∧
    Named r.pattern f ∧ r.pattern.map f=r.query ∧ Over (Leaves.Vis I E) r.query ∧
    ¬Same (Path E H) (Path E G) r.query

def Replay (n : Nat) (p : HistoryArtifact.Packet) (r : Probe) :=
  Shows n p.ids (row (members p.ids) (graph p.high)) (row (members p.ids) (graph p.low)) r

theorem rejects {r : Probe} (t : Shows n v H G r) : ¬AtMost n (members v) H G r.pattern := by
  obtain ⟨_,E,f,_,a,b,c,d,y,e,o,z⟩ := t
  intro h
  have u := h E a b c d f y (by rwa [e])
  exact z (e ▸ u)

theorem entries (e : ∀ i, i∈w ↔ E.fresh i) :
    ∀ i v, (i,v)∈HistorySchedule.rows E w ↔ E.fresh i ∧ E.parents i=v := by
  intro i v
  simp only [HistorySchedule.rows,List.mem_map,Prod.mk.injEq,e]
  exact ⟨fun ⟨_,a,b,c⟩ => b ▸ And.intro a c,fun ⟨a,b⟩ => ⟨i,a,rfl,b⟩⟩

theorem plainEq (d : Bool) (r : Probe) :
    Replay n (plain d) r ↔ Shows n [0,1] (path d true) (path d false) r := by
  have h : ∀ b, graph (HistoryDeletion.emit d b)=HistoryDeletion.chain d b := by
    intro b
    funext i j
    exact propext HistoryDeletion.emitLaw
  dsimp only [Replay,plain]
  rw [h,h,HistoryArtifact.pair]

#print axioms rejects
#print axioms entries
#print axioms plainEq
end HistoryProbe
end Envelope
