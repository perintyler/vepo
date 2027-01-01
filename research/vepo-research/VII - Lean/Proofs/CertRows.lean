import CertLine
namespace Envelope
namespace HistoryCertificate
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem lift (h : Bound (members v) H B) (g : Bound (members v) G B)
    (l : HistoryReplay.Valid S v o) (m : Mixed v) (a : Picks H v c) (b : ¬Picks G v c)
    (e : 1≤n) : Shows n v.eraseDups H G (unary B o) := by
  have s := HistoryShape.subset l.2.1
  have u := HistoryReplay.over l
  have t := picked (mixedFace l m)
  have q : o.selected.map o.rename⊆v.eraseDups := by
    rw [l.2.2]
    exact fun _ x => List.mem_eraseDups.mpr x
  dsimp only [Shows]
  rw [HistoryArtifact.support]
  refine ⟨HistoryLine.order (fun i p => h.visible _ (List.mem_eraseDups.mp p)) q t,
    future B o,tip B 0,entries (fun _ => HistoryLine.listedIDs s),?_,HistoryLine.sep h,
    HistoryLine.sep g,fun _ _ => e,HistoryShape.distinct _ _ _,rfl,?_,change h g l m a b⟩
  · exact HistoryLine.legal s (fun i p => h.visible _ (List.mem_eraseDups.mp p)) q
      (fun _ x => List.mem_eraseDups.mp x) t
  intro i z
  obtain ⟨j,y,rfl⟩ := List.mem_map.mp z
  exact .inr ⟨j,y,rfl⟩

theorem ordinaryLine (l : HistoryReplay.Valid S v o) (m : Mixed v) (e : 1≤n) :
    Replay n (HistoryArtifact.ordinary v) (unary (CoverDAG.ceiling v) o) := by
  dsimp only [Replay,HistoryArtifact.ordinary]
  rw [HistoryArtifact.support]
  exact lift (oldBound v true) (oldBound v false) l m ⟨HistoryShape.two m,_,before m⟩
    (fun ⟨_,_,t⟩ => after m t) e

theorem bridgeLine (l : HistoryReplay.Valid S v o) (m : Mixed v) (e : 1≤n) :
    Replay n (bridge v) (unary (HistoryBridge.ceiling v) o) := by
  have t := marks m
  have eq : ∀ b, graph (HistoryBridge.emit v (mark v 0) (mark v 1) b)=
      HistoryBridge.graph v (mark v 0) (mark v 1) b := HistoryBridge.printedEq t
  dsimp only [Replay,bridge]
  rw [HistoryArtifact.support,eq,eq]
  exact lift (cut (HistoryBridge.finite t true)) (cut (HistoryBridge.finite t false)) l m
    (HistoryBridge.changed t).1 (HistoryBridge.changed t).2 e

#print axioms lift
#print axioms ordinaryLine
#print axioms bridgeLine
end HistoryCertificate
end Envelope
