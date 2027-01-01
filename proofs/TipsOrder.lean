import TipsBest
namespace Envelope
namespace HistoryTips
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat}
def ids (w v : Word) (B : Nat) := spare w v B 0 ++ v.eraseDups.map (tip B 0)

theorem order (h : ∀ i∈u, i<B) (e : v.map F⊆u) :
    Ready u (rows (fork w v B a F) (ids w v B)) := by
  apply HistorySchedule.append
  · apply batch (spareDistinct ..)
    intro i p
    have z := (root (a:=a) (F:=F) p).2
    exact ⟨fun r => low (by have := h _ r;omega) p,by rw [z];exact List.nil_subset _⟩
  apply batch (namedMap (HistoryShape.distinct _ _ _) (Arms.distinct _))
  intro i t
  obtain ⟨x,q,rfl⟩ := List.mem_map.mp t
  have b := List.mem_eraseDups.mp q
  constructor
  · intro r
    rcases List.mem_append.mp r with p|p
    · have := h _ p
      unfold tip at this;omega
    exact HistoryShape.kept b p
  rw [parents,ite_eq_left b]
  intro j p
  apply List.mem_append.mpr
  rcases List.mem_cons.mp p with rfl|r
  · exact .inl (e (List.mem_map_of_mem b))
  right
  split at r
  · exact r
  simp at r

theorem listedIDs (s : v⊆w) :
    i∈ids w v B ↔ (fork w v B a F).fresh i := by
  rw [ids,List.mem_append,spareMem,List.mem_map]
  constructor
  · rintro (⟨x,p,_,rfl⟩|⟨x,p,rfl⟩)
    · exact ⟨x,p,rfl⟩
    exact ⟨x,s (List.mem_eraseDups.mp p),rfl⟩
  rintro ⟨x,p,rfl⟩
  by_cases b : x∈v
  · exact .inr ⟨x,List.mem_eraseDups.mpr b,rfl⟩
  exact .inl ⟨x,p,b,rfl⟩

theorem shallow (p : (fork w v B a F).fresh i)
    (q : j∈(fork w v B a F).parents i) (r : (fork w v B a F).fresh j)
    (h : Over I (v.map F)) (b : Bound I H B) :
    (fork w v B a F).parents j=[] := by
  obtain ⟨x,_,rfl⟩ := p
  rw [parents] at q
  split at q
  · next t =>
    rcases List.mem_cons.mp q with rfl|z
    · exact ((sep b).1 _ (h _ (List.mem_map_of_mem t)) r).elim
    split at z
    · exact (root z).2
    simp at z
  simp at q

#print axioms order
#print axioms listedIDs
#print axioms shallow
end HistoryTips
end Envelope
