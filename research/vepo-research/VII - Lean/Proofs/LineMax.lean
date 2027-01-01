import LineCore
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat} {f : Nat → Bool}

theorem survives (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (b : a∈v) (u : i∈w) :
    (∀ z∈w.map (tip B 0), z≠tip B 0 i → ¬Reach (Path (line w v B a F) H) z (tip B 0 i))
      ↔ i∈v := by
  constructor
  · intro r
    apply Classical.byContradiction
    intro e
    have d : tip B 0 i∈spare w v B 0 := spareMem.mpr ⟨i,u,e,rfl⟩
    apply r _ (List.mem_map_of_mem (s b)) (fun z => HistoryShape.kept b (z.symm ▸ d))
    exact hit (start s b) (List.mem_cons_of_mem _ (by simpa only [stem,ite_true] using d))
  rintro p z t e ⟨n,r⟩
  obtain ⟨x,q,rfl⟩ := List.mem_map.mp t
  have l : B≤tip B 0 i := by unfold tip;omega
  by_cases c : x∈v
  · rcases inStem c h s o r l with z|z
    · exact e z.symm
    exact HistoryShape.kept p z.2
  have d : tip B 0 x∈spare w v B 0 := spareMem.mpr ⟨x,q,c,rfl⟩
  exact HistoryShape.kept p (highFrom h (sep h) (o _ (List.mem_map_of_mem b)) spares d r l)

theorem trim (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F))
    (p : a∈v) (q : v=w.eraseDups.filter f) :
    maxima (Path (line w v B a F) H) (w.map (tip B 0))=v.map (tip B 0) := by
  rw [maxima,ordered (HistoryShape.distinct _ _ _),List.filter_map]
  apply congrArg (List.map _)
  conv => rhs;rw [q]
  apply List.filter_congr
  intro i u
  apply Bool.eq_iff_iff.mpr
  simp only [Function.comp_apply,decide_eq_true_eq,survives h s o p (List.mem_eraseDups.mp u)]
  rw [q]
  simp [u]

#print axioms survives
#print axioms trim
end HistoryLine
end Envelope
