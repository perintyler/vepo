import LineSum
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat}

theorem sums (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (m : Mixed v) :
    Sum (Path (line w v B a F) H) (v.map (tip B 0)) c n ↔
    ∃ t, Sum H (v.map F) c t ∧ n=t+offset w v B a v := by
  by_cases l : c<B
  · exact add h s o (List.Subset.refl _) l
  refine ⟨fun q => (l (below h s o m q)).elim,?_⟩
  rintro ⟨_,q,_⟩
  obtain ⟨i,p,_⟩ := m
  obtain ⟨_,r⟩ := Copies.common q _ (List.mem_map_of_mem p)
  exact (l (h.row _ _ _ r).2).elim

theorem best (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (m : Mixed v) :
    Best (Path (line w v B a F) H) (v.map (tip B 0)) c n ↔
    ∃ t, Best H (v.map F) c t ∧ n=t+offset w v B a v := by
  constructor
  · intro r
    obtain ⟨t,q,e⟩ := (sums h s o m).mp r.1
    refine ⟨t,⟨q,?_⟩,e⟩
    intro d b l
    have z := r.2 d (b+offset w v B a v) ((sums h s o m).mpr ⟨b,l,rfl⟩)
    unfold Before at z ⊢
    omega
  rintro ⟨t,q,rfl⟩
  refine ⟨(sums h s o m).mpr ⟨_,q.1,rfl⟩,?_⟩
  intro d b l
  obtain ⟨j,y,rfl⟩ := (sums h s o m).mp l
  have z := q.2 _ _ y
  unfold Before at z ⊢
  omega

theorem winner (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (m : Mixed v) :
    Picks (Path (line w v B a F) H) (v.map (tip B 0)) c ↔ Picks H (v.map F) c := by
  simp only [Picks,List.length_map,best h s o m]
  exact ⟨fun ⟨l,_,_,q,_⟩ => ⟨l,_,q⟩,fun ⟨l,_,q⟩ => ⟨l,_,_,q,rfl⟩⟩

#print axioms sums
#print axioms best
#print axioms winner
end HistoryLine
end Envelope
