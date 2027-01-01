import CertPrint
import LayerBook
import EmitScore
namespace Envelope
namespace HistoryAnswer
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe HistoryCertificate AuditWalk
variable {es gs : Edges} {s t : Outcome}
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

abbrev View := Word × Option Nat × Option Nat

def ids (t : Report) : View := (t.1,t.2.1.map Prod.fst,t.2.2.map Prod.fst)

theorem picked (a : Answers es w s) : s.map Prod.fst=some i ↔ Picks (Walk es) w i := by
  constructor
  · intro e
    obtain ⟨⟨c,n⟩,u,h⟩ := Option.map_eq_some_iff.mp e
    obtain ⟨l,b⟩ := (a _ _).mp u
    exact ⟨l,n,h ▸ b⟩
  rintro ⟨l,n,b⟩
  rw [(a i n).mpr ⟨l,b⟩]
  rfl

theorem iffID (a : Answers es w s) (b : Answers gs v t) :
    s.map Prod.fst=t.map Prod.fst ↔ ∀ i, Picks (Walk es) w i ↔ Picks (Walk gs) v i := by
  simp only [← picked a,← picked b]
  cases s <;> cases t <;> simp
  exact ⟨fun e => by rw [e];simp,fun h => (h _).mpr rfl⟩

theorem law :
    ids (WalkLayers.observe es w)=ids (WalkLayers.observe gs w) ↔
      Same (Walk es) (Walk gs) w := by
  generalize e : WalkLayers.observe es w=r
  generalize f : WalkLayers.observe gs w=z
  obtain ⟨u,s,t⟩ := r
  obtain ⟨v,x,y⟩ := z
  obtain ⟨rfl,a,b⟩ := WalkLayers.observed.mp e
  obtain ⟨rfl,c,d⟩ := WalkLayers.observed.mp f
  simp only [ids,Prod.mk.injEq,iffID a c,iffID b d,Same]

#print axioms picked
#print axioms iffID
#print axioms law
end HistoryAnswer
end Envelope
