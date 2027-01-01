import ProbeCharge
namespace Envelope
namespace HistoryProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact
variable {on detour : Bool}

def start (w : Word) := 5+w.sum
def setup (w : Word) :=
  wire w w (start w) 3 (mark w 0) (enter (mark w 0)) (fee (mark w 0))

def labels (w : Word) :=
  spare w w (start w) 3 ++ List.range' (start w) (2*3+1) ++ w.eraseDups.map (tip (start w) 3)

def binary (w : Word) : Probe :=
  ⟨w,HistorySchedule.rows (setup w) (labels w),w.map (tip (start w) 3)⟩

theorem ids : i∈labels w ↔ (setup w).fresh i := by
  rw [labels,noSpare,List.nil_append]
  simp only [List.mem_append,List.mem_range'_1,List.mem_map,List.mem_eraseDups]
  constructor
  · rintro (⟨a,b⟩|⟨x,p,rfl⟩)
    · exact .inl ⟨a,by omega⟩
    exact .inr ⟨x,p,rfl⟩
  rintro (⟨a,b⟩|⟨x,p,rfl⟩)
  · exact .inl ⟨a,by omega⟩
  exact .inr ⟨x,p,rfl⟩

theorem order (w : Word) : Ready [0,1] (binary w).schedule := by
  apply HistorySchedule.schedule
  · intro i p
    simp [start] at *
    omega
  intro i p
  have u := landing _ w i p
  simp [Visible] at *
  omega

theorem count (w : Word) : (binary w).schedule.length=width w+7 := by
  simp [binary,HistorySchedule.rows,labels,noSpare,width,Nat.add_comm]

theorem limit (w : Word) (on : Bool) : Bound Visible (path true on) (start w) :=
  raiseBound (cut (box true on)) (Nat.le_add_right _ _)

#print axioms ids
#print axioms order
#print axioms count
#print axioms limit
end HistoryProbe
end Envelope
