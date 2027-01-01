import TipsCore
namespace Envelope
namespace HistoryTips
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {F : Nat → Nat} {f : Nat → Bool}

theorem path (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (p : i∈v) :
    Path (fork w v B a F) H (tip B 0 i) c n ↔
    (c=tip B 0 i ∧ n=0) ∨ (∃ d, H (F i) c d ∧ n=d+1) ∨
    (i=a ∧ c∈spare w v B 0 ∧ n=1) := by
  rw [branch (sep h) ⟨i,s p,rfl⟩,parents,ite_eq_left p]
  apply or_congr Iff.rfl
  constructor
  · rintro ⟨y,t,d,r,rfl⟩
    rcases List.mem_cons.mp t with rfl|b
    · exact .inl ⟨d,(fromOld (sep h) (o _ (List.mem_map_of_mem p))).mp r,rfl⟩
    split at b
    · obtain ⟨e,l⟩ := root (a:=a) (F:=F) b
      rw [branch (sep h) e,l] at r
      obtain ⟨rfl,rfl⟩ := (by simpa using r : c=y ∧ d=0)
      exact .inr ⟨by assumption,b,rfl⟩
    simp at b
  rintro (⟨d,t,rfl⟩|⟨rfl,t,rfl⟩)
  · exact ⟨_,by simp,d,.old t,rfl⟩
  exact ⟨c,by simp [t],0,.self (root t).1,rfl⟩

theorem survives (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F)) (b : a∈v) (u : i∈w) :
    (∀ z∈w.map (tip B 0), z≠tip B 0 i → ¬Reach (Path (fork w v B a F) H) z (tip B 0 i))
      ↔ i∈v := by
  constructor
  · intro r
    apply Classical.byContradiction
    intro e
    have d : tip B 0 i∈spare w v B 0 := spareMem.mpr ⟨i,u,e,rfl⟩
    exact r _ (List.mem_map_of_mem (s b)) (fun z => HistoryShape.kept b (z.symm ▸ d))
      ⟨1,(path h s o b).mpr (.inr (.inr ⟨rfl,d,rfl⟩))⟩
  rintro p z t e ⟨n,r⟩
  obtain ⟨x,q,rfl⟩ := List.mem_map.mp t
  by_cases c : x∈v
  · rcases (path h s o c).mp r with l|⟨_,l,_⟩|l
    · exact e l.1.symm
    · have := (h.row _ _ _ l).2
      unfold tip at this;omega
    exact HistoryShape.kept p l.2.1
  rw [branch (sep h) ⟨x,q,rfl⟩,parents,ite_eq_right c] at r
  simp [Ne.symm e] at r

theorem trim (h : Bound I H B) (s : v⊆w) (o : Over I (v.map F))
    (p : a∈v) (q : v=w.eraseDups.filter f) :
    maxima (Path (fork w v B a F) H) (w.map (tip B 0))=v.map (tip B 0) := by
  rw [maxima,ordered (HistoryShape.distinct _ _ _),List.filter_map]
  apply congrArg (List.map _)
  conv => rhs;rw [q]
  apply List.filter_congr
  intro i u
  apply Bool.eq_iff_iff.mpr
  simp only [Function.comp_apply,decide_eq_true_eq,survives h s o p (List.mem_eraseDups.mp u)]
  rw [q]
  simp [u]

#print axioms path
#print axioms survives
#print axioms trim
end HistoryTips
end Envelope
