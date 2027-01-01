import LineBest
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat}
def ids (w v : Word) (B : Nat) := (spare w v B 0).reverse ++ v.eraseDups.map (tip B 0)

theorem order (h : ∀ i∈u, i<B) (e : v.map F⊆u) (p : a∈v) :
    Ready u (rows (line w v B a F) (ids w v B)) := by
  apply HistorySchedule.append
  · apply readyChain (spareDistinct ..) spares (e (List.mem_map_of_mem p))
    exact fun _ t r => low (by have := h _ r;omega) t
  apply batch (namedMap (HistoryShape.distinct _ _ _) (Arms.distinct _))
  intro i t
  obtain ⟨x,q,rfl⟩ := List.mem_map.mp t
  have b := List.mem_eraseDups.mp q
  constructor
  · intro r
    rcases List.mem_append.mp r with l|l
    · have := h _ l
      unfold tip at this;omega
    exact HistoryShape.kept b (List.mem_reverse.mp l)
  rw [parents b]
  intro j r
  obtain rfl := List.mem_singleton.mp r
  apply List.mem_append.mpr
  rcases front (w:=stem w v B a x) (b:=F x) with z|z
  · rw [z]
    exact .inl (e (List.mem_map_of_mem b))
  right
  apply List.mem_reverse.mpr
  unfold stem at z
  split at z
  · next y => simpa only [stem,ite_eq_left y] using z
  simp at z

theorem listedIDs (s : v⊆w) :
    i∈ids w v B ↔ (line w v B a F).fresh i := by
  rw [ids,List.mem_append,List.mem_reverse,← List.mem_append]
  exact HistoryTips.listedIDs (B:=B) (i:=i) (a:=a) (F:=F) s

theorem legal (s : v⊆w) (h : ∀ i∈u, i<B) (e : v.map F⊆u) (t : Over I u) (p : a∈v) :
    Legal I (line w v B a F) := by
  constructor
  · refine ⟨B+2+w.sum,?_⟩
    rintro _ ⟨x,q,rfl⟩
    have := HistoryShape.limit q
    unfold tip;omega
  refine ⟨fun z => (ids w v B).idxOf z,?_⟩
  intro i l j r
  rcases earlier (order h e p) ((listedIDs s).mpr l) r with y|⟨z,b⟩
  · exact .inl (t _ y)
  exact .inr ⟨(listedIDs s).mp z,b⟩

#print axioms order
#print axioms listedIDs
#print axioms legal
end HistoryLine
end Envelope
