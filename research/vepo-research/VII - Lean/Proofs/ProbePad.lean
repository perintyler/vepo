import ProbeOld
namespace Envelope
namespace HistoryProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact
variable {on detour : Bool}

def isolatedIDs (w : Word) := w.eraseDups.map (fun i => 5+i)
def padded (w : Word) : Probe :=
  ⟨w,HistorySchedule.rows (pad w 5) (isolatedIDs w),
    w.map (HistoryZero.name 5 (mark w 0) (mark w 1) 0 1)⟩

theorem isolatedOrder (w : Word) : Ready [0,1] (padded w).schedule := by
  apply batch
  · exact namedMap (fun i _ j _ e => Nat.add_left_cancel e) (Arms.distinct w)
  intro i p
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp p
  simp [pad];omega

theorem isolatedList : i∈isolatedIDs w ↔ (pad w 5).fresh i := by
  simp only [isolatedIDs,List.mem_map,List.mem_eraseDups,pad]
  exact ⟨fun ⟨x,p,e⟩ => ⟨x,p,e.symm⟩,fun ⟨x,p,e⟩ => ⟨x,p,e.symm⟩⟩

theorem reach (t : Mixed w) : Replay n (plain false) (padded w) := by
  have p := marks t
  have h := cut (box false true)
  have g := cut (box false false)
  rw [plainEq]
  dsimp only [Shows]
  rw [HistoryArtifact.pair]
  refine ⟨isolatedOrder w,pad w 5,HistoryZero.name 5 (mark w 0) (mark w 1) 0 1,
    entries (fun _ => isolatedList),HistoryZero.legal,HistoryZero.sep h,HistoryZero.sep g,
    fun _ _ => Nat.zero_le _,?_,rfl,?_,?_⟩
  · intro i _ j _ y
    unfold HistoryZero.name at y
    repeat' first | split at y | omega
  · intro i b
    obtain ⟨j,r,rfl⟩ := List.mem_map.mp b
    unfold HistoryZero.name
    split
    · exact .inl (by simp [Visible])
    split
    · exact .inl (by simp [Visible])
    exact .inr ⟨j,r,rfl⟩
  intro e
  dsimp only [padded,path] at e
  have q := HistoryZero.marked h (by decide : (0:Nat)≠1) p.1 p.2.1 p.2.2
  rw [e.1,HistoryZero.marked g (by decide : (0:Nat)≠1) p.1 p.2.1 p.2.2] at q
  have a : ¬Reach (path false false) 0 1 := by
    rintro ⟨_,_,d⟩
    have := HistoryDeletion.length d
    simp at this
  exact q.mp a ⟨_,HistoryDeletion.short false⟩

#print axioms isolatedOrder
#print axioms isolatedList
#print axioms reach
end HistoryProbe
end Envelope
