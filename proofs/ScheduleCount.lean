import ScheduleTips
namespace Envelope
namespace HistorySchedule
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay

variable {o : Origin}

def allIDs (o : Origin) (v : Word) :=
  List.range' (startAt o v) (2*base v+1) ++ o.original.eraseDups.map (name o v)

theorem allDistinct (o : Origin) (v : Word) : (allIDs o v).Nodup := by
  refine List.nodup_append.mpr ⟨List.nodup_range',namedMap
    (HistoryShape.distinct _ _ _) (Arms.distinct _),?_⟩
  intro i p j q e
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp q
  have := List.mem_range'_1.mp p
  unfold name tip at e
  omega

theorem eachOnce (h : Valid S v o) : (freshIDs o v).Nodup :=
  (distinctRows (E:=future o v) (w:=freshIDs o v) (ready h)).1

theorem reorder (h : Valid S v o) : (freshIDs o v).Perm (allIDs o v) := by
  apply (List.perm_ext_iff_of_nodup (eachOnce h) (allDistinct o v)).mpr
  intro i
  rw [freshLaw h,allIDs,List.mem_append,List.mem_range'_1,List.mem_map]
  constructor
  · rintro (⟨l,b⟩|⟨x,p,rfl⟩)
    · exact .inl ⟨l,by omega⟩
    exact .inr ⟨x,List.mem_eraseDups.mpr p,rfl⟩
  rintro (⟨l,b⟩|⟨x,p,rfl⟩)
  · exact .inl ⟨l,by omega⟩
  exact .inr ⟨x,List.mem_eraseDups.mp p,rfl⟩

theorem count (h : Valid S v o) :
    (appends o v).length=width o.original+2*v.length+3 := by
  rw [appends,List.length_map,(reorder h).length_eq,allIDs,List.length_append,
    List.length_range',List.length_map]
  unfold width base
  omega

#print axioms allDistinct
#print axioms eachOnce
#print axioms reorder
#print axioms count
end HistorySchedule
end Envelope
