import ShapeCost
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

open HistoryCaps

theorem subset (t : Face w v) : v⊆w := by
  rcases t with rfl|⟨P,rfl⟩
  · exact List.Subset.refl _
  exact fun _ u => List.mem_eraseDups.mp (List.mem_filter.mp u).1

theorem compareAt (h : Bound I H B) (g : Bound I G B) (l : w.sum<B)
    (r : Seen I H G w) (j : Face w v) (o : Over I (v.map F))
    (p : y∈v) (z : y≠a) (t : a∈v) (b : c<B) :
    (∃ n, Best H (v.map F) c n ∧ n≤total k D v) ↔
    (∃ n, Best G (v.map F) c n ∧ n≤total k D v) := by
  have s := subset j
  rw [← cost h l s o p z t b,← cost g l s o p z t b]
  have e := r (wire w v B k a F D) (lawfulWire o) (wireSep h) (wireSep g)
    (tip B k) (distinct w B k) (visibleTip w B k)
  rcases j with rfl|⟨P,q⟩
  · exact e.2.1 c
  have u := e.2.2 c
  rwa [trim h l s o t q,trim g l s o t q] at u

theorem raiseBound (h : Bound I H B) (l : B≤k) : Bound I H k :=
  ⟨fun _ i => Nat.lt_of_lt_of_le (h.visible _ i) l,fun _ _ _ p =>
    ⟨(h.row _ _ _ p).1,Nat.lt_of_lt_of_le (h.row _ _ _ p).2 l⟩⟩

theorem lower (h : Bound I H B) (g : Bound I G B) (r : Seen I H G w)
    (j : Face w v) (m : Mixed v) (o : Over I (v.map F)) (q : Best H (v.map F) c n) :
    ∃ t, Best G (v.map F) c t ∧ t≤n := by
  obtain ⟨y,p,a,t,z⟩ := m
  let T := B+w.sum+1
  have u : B≤T := by unfold T;omega
  have l : w.sum<T := by unfold T;omega
  obtain ⟨_,b⟩ := Copies.common q.1 _ (List.mem_map_of_mem p)
  have d := ((raiseBound h u).row _ _ _ b).2
  let D := fun i => Copies.dist H (F i) c
  have e := compareAt (k:=n) (D:=D) (raiseBound h u) (raiseBound g u) l r j o p z t d
  have a : total n D v=n := by
    have f := matchTotal q
    simp only [total,List.map_map] at f
    exact f
  rw [a] at e
  exact e.mp ⟨n,q,Nat.le_refl _⟩

#print axioms compareAt
#print axioms lower
end HistoryShape
end Envelope
