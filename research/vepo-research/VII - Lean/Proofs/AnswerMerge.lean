import AnswerPaths
namespace Envelope
namespace HistoryAnswer
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe HistoryCertificate AuditWalk
variable {es gs : Edges} {s t : Outcome}
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem winners (a : EmitGraph.Matches v es E gs) (o : Over (Leaves.Vis (members v) E) w) :
    Picks (Walk (es++gs)) w c ↔ Picks (Path E (expose v es)) w c :=
  and_congr Iff.rfl (exists_congr (EmitGraph.exactScore a o c))

theorem actual (a : EmitGraph.Matches v es E (extra r)) (b : EmitGraph.Matches v gs E (extra r))
    (o : Over (Leaves.Vis (members v) E) r.query) :
    Same (Walk (es++extra r)) (Walk (gs++extra r)) r.query ↔
      Same (Path E (expose v es)) (Path E (expose v gs)) r.query := by
  have u : ∀ H, Over (Leaves.Vis (members v) E) (maxima H r.query) :=
    fun _ _ p => o _ (List.mem_eraseDups.mp (List.mem_filter.mp p).1)
  unfold Same
  rw [EmitGraph.sameMaxima a o,EmitGraph.sameMaxima b o]
  simp only [winners a o,winners b o,winners a (u _),winners b (u _)]

def play (es : Edges) (r : Probe) := WalkLayers.observe (es++extra r) r.query

theorem distinguish (h : HistoryArtifact.Valid m n Q P p)
    (q : Replay n p r) (l : Late p.bound r) :
    ids (play p.high r)≠ids (play p.low r) := by
  rw [play,play,Ne,law]
  unfold Replay at q
  rw [exposeEq,exposeEq] at q
  obtain ⟨_,E,_,t,a,b,c,_,_,_,o,z⟩ := q
  exact fun e => z ((actual (realize t a b h.2.1 l) (realize t a c h.2.2.1 l) o).mp e)

#print axioms winners
#print axioms actual
#print axioms distinguish
end HistoryAnswer
end Envelope
