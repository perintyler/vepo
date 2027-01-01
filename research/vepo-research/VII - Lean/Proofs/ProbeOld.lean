import ProbeCore
namespace Envelope
namespace HistoryProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact
variable {on detour : Bool}

def original (w : Word) : Probe := ⟨w,[],w⟩

theorem input (h : Bound (members w) H B) (g : Bound (members w) G B)
    (z : ¬Same H G w) : Shows n w.eraseDups H G (original w) := by
  have t := Leaves.baseRoom (members w) B
  have o : Over (members w) w := fun _ q => q
  dsimp only [Shows,original]
  rw [HistoryArtifact.support]
  refine ⟨by trivial,_,id,?_,t.legal,Leaves.sep h t.late,Leaves.sep g t.late,
    fun _ a => False.elim a,fun _ _ _ _ e => e,List.map_id _,fun _ p => .inl p,?_⟩
  · exact fun _ _ => ⟨by simp,fun r => False.elim r.1⟩
  exact fun d => z ((HistoryZero.sameOld (Leaves.sep h t.late) (Leaves.sep g t.late) o).mp d)

theorem ordinaryOld (t : Mixed w) : Replay n (HistoryArtifact.ordinary w) (original w) := by
  dsimp only [Replay,HistoryArtifact.ordinary]
  rw [HistoryArtifact.support]
  exact input (oldBound w true) (oldBound w false) (HistoryOld.change t)

theorem bridgeOld (t : Mixed w) : Replay n (bridge w) (original w) := by
  have p := marks t
  have eq : ∀ b, graph (HistoryBridge.emit w (mark w 0) (mark w 1) b)=
      HistoryBridge.graph w (mark w 0) (mark w 1) b := HistoryBridge.printedEq p
  dsimp only [Replay,bridge]
  rw [HistoryArtifact.support,eq,eq]
  exact input (cut (HistoryBridge.finite p true)) (cut (HistoryBridge.finite p false))
    (fun d => (HistoryBridge.changed p).2 ((d.2.1 _).mp (HistoryBridge.changed p).1))

#print axioms input
#print axioms ordinaryOld
#print axioms bridgeOld
end HistoryProbe
end Envelope
