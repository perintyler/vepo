import ShapeRoute
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

open HistoryCaps

theorem target (h : Bound I H B) (l : w.sum<B) (s : v⊆w)
    (p : i∈v) (r : Path (rails (fun i => i∈v) B k a D) (pull v F H)
        (tip B k i) (tip B k j) n) : j=i := by
  rcases (fromTip (pullBound h l s) p).mp r with ⟨e,_⟩|⟨_,u,_⟩|⟨t,_,z,e⟩
  · unfold tip at e;omega
  · have := (h.row _ _ _ u.2).2
    unfold tip at this;omega
  have := (railRange (B:=B) (b':=decide (i=a)) (Nat.le_trans z (Nat.min_le_left _ _))).2
  unfold tip at e;omega

theorem distinct (w : Word) (B k : Nat) : Named w (tip B k) := by
  intro i _ j _ e
  unfold tip at e;omega

theorem visibleTip (w : Word) (B k : Nat) :
    Over (fun x => I x ∨ (wire w v B k a F D).fresh x) (w.map (tip B k)) := by
  intro i u
  obtain ⟨j,t,rfl⟩ := List.mem_map.mp u
  exact .inr (.inr ⟨j,t,rfl⟩)

theorem survives (h : Bound I H B) (l : w.sum<B) (s : v⊆w)
    (o : Over I (v.map F)) (p : a∈v) (u : i∈w) :
    (∀ z∈w.map (tip B k), z≠tip B k i →
      ¬Reach (Path (wire w v B k a F D) H) z (tip B k i)) ↔ i∈v := by
  constructor
  · intro r
    by_cases y : i∈v
    · exact y
    have t : tip B k i∈spare w v B k := spareMem.mpr ⟨i,u,y,rfl⟩
    apply False.elim
    apply r _ (List.mem_map_of_mem (s p))
    · exact fun e => kept p (e.symm ▸ t)
    exact ⟨1,(active h l s o p).mpr (.inr ⟨rfl,t,rfl⟩)⟩
  rintro t z mz ne ⟨n,r⟩
  obtain ⟨j,b,rfl⟩ := List.mem_map.mp mz
  by_cases q : j∈v
  · rcases (active h l s o q).mp r with a|a
    · exact ne (congrArg _ (target h l s q a).symm)
    exact kept t a.2.1
  exact ne ((dropped h b q).mp r).1.symm

theorem trim (h : Bound I H B) (l : w.sum<B) (s : v⊆w)
    (o : Over I (v.map F)) (p : a∈v) (q : v=w.eraseDups.filter P) :
    maxima (Path (wire w v B k a F D) H) (w.map (tip B k))=v.map (tip B k) := by
  rw [maxima,ordered (distinct w B k),List.filter_map]
  apply congrArg (List.map _)
  conv => rhs;rw [q]
  apply List.filter_congr
  intro i u
  apply Bool.eq_iff_iff.mpr
  simp only [Function.comp_apply,decide_eq_true_eq,survives h l s o p (List.mem_eraseDups.mp u)]
  rw [q]
  simp [u]

#print axioms target
#print axioms survives
#print axioms trim
end HistoryShape
end Envelope
