import LeastGraph
namespace Envelope
namespace HistoryReplay
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps

structure Origin where
  original : Word
  selected : Word
  rename : Nat → Nat

def Valid (S : List Word) (v : Word) (o : Origin) :=
  o.original∈S ∧ Face o.original o.selected ∧ o.selected.map o.rename=v

def origins (S : List Word) (v : Word) : List Origin :=
  S.flatMap fun w => (HistorySolver.faces w).flatMap fun u =>
    ((maps 0 v.eraseDups u.eraseDups).filter fun f => u.map f == v).map fun f => ⟨w,u,f⟩

def locate (S : List Word) (v : Word) := (origins S v).head?

theorem sound (p : locate S v=some o) : Valid S v o := by
  have t : o∈origins S v := List.mem_of_mem_head? (by rw [← locate,p];simp)
  obtain ⟨w,h,r⟩ := List.mem_flatMap.mp t
  obtain ⟨u,a,b⟩ := List.mem_flatMap.mp r
  obtain ⟨f,c,rfl⟩ := List.mem_map.mp b
  exact ⟨h,HistorySolver.face.mp a,eq_of_beq (List.mem_filter.mp c).2⟩

theorem complete (t : Targets k (listed S) v) : ∃ o, locate S v=some o := by
  obtain ⟨_,_,u,⟨_,w,h,r⟩,f,rfl⟩ := t
  obtain ⟨g,b,e⟩ := sampleMap 0 (w:=u.eraseDups) (xs:=(u.map f).eraseDups) (f:=f)
    (fun _ p => List.mem_eraseDups.mpr (List.mem_map_of_mem (List.mem_eraseDups.mp p)))
  have z : u.map g=u.map f := List.map_congr_left fun _ p => e _ (List.mem_eraseDups.mpr p)
  have a : Origin.mk w u g∈origins S (u.map f) :=
    List.mem_flatMap.mpr ⟨w,h,List.mem_flatMap.mpr ⟨u,HistorySolver.face.mpr r,
      List.mem_map.mpr ⟨g,List.mem_filter.mpr ⟨b,beq_iff_eq.mpr z⟩,rfl⟩⟩⟩
  unfold locate
  cases q : (origins S (u.map f)).head? with
  | none => simp [List.head?_eq_none_iff.mp q] at a
  | some o => exact ⟨o,rfl⟩

#print axioms sound
#print axioms complete
end HistoryReplay
end Envelope
