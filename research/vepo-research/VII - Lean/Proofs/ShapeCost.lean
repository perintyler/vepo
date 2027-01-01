import ShapeMax
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

open HistoryCaps

theorem sums (h : Bound I H B) (l : w.sum<B) (s : v⊆w)
    (o : Over I (v.map F)) (p : y∈v) (z : y≠a) :
    Sum (Path (wire w v B k a F D) H) (v.map (tip B k)) c n ↔
    Sum (Path (rails (fun i => i∈v) B k a D) (pull v F H)) (v.map (tip B k)) c n := by
  by_cases u : c∈spare w v B k
  · obtain ⟨i,_,r,rfl⟩ := spareMem.mp u
    have bad : ∀ j, ¬Path (rails (fun i => i∈v) B k a D) (pull v F H)
        (tip B k y) (tip B k i) j := fun _ t => r ((target h l s p t).symm ▸ p)
    constructor
    · intro t
      obtain ⟨_,q⟩ := Copies.common t _ (List.mem_map_of_mem p)
      rcases (active h l s o p).mp q with b|b
      · exact (bad _ b).elim
      exact (z b.1).elim
    intro t
    obtain ⟨_,q⟩ := Copies.common t _ (List.mem_map_of_mem p)
    exact (bad _ q).elim
  suffices e : ∀ u : Word, u⊆v → ∀ m,
      Sum (Path (wire w v B k a F D) H) (u.map (tip B k)) c m ↔
      Sum (Path (rails (fun i => i∈v) B k a D) (pull v F H)) (u.map (tip B k)) c m from
    e _ (List.Subset.refl _) _
  intro t
  induction t with
  | nil => intros;rfl
  | cons i t ih =>
    intro r m
    have q := r (List.mem_cons_self ..)
    have d : t⊆v := fun _ b => r (List.mem_cons_of_mem _ b)
    simp only [List.map_cons,Sum,active h l s o q,ih d,u,false_and,and_false,or_false]

theorem pullSum (s : u⊆v) :
    Sum (pull v F H) u c n ↔ Sum H (u.map F) c n := by
  induction u generalizing n with
  | nil => rfl
  | cons i u ih =>
    have d : u⊆v := fun _ b => s (List.mem_cons_of_mem _ b)
    simp only [List.map_cons,Sum,pull,s (List.mem_cons_self ..),true_and,ih d]

theorem cost (h : Bound I H B) (l : w.sum<B) (s : v⊆w)
    (o : Over I (v.map F)) (p : y∈v) (z : y≠a) (t : a∈v) (b : c<B) :
    Picks (Path (wire w v B k a F D) H) (v.map (tip B k)) c ↔
      ∃ n, Best H (v.map F) c n ∧ n≤total k D v := by
  have e : Picks (Path (wire w v B k a F D) H) (v.map (tip B k)) c ↔
      Picks (Path (rails (fun i => i∈v) B k a D) (pull v F H)) (v.map (tip B k)) c := by
    simp only [Picks,Best,sums h l s o p z]
  rw [e,railThreshold (pullBound h l s) (fun _ m => m) t p (Ne.symm z)
    (HistoryShape.two ⟨y,p,a,t,z⟩) b]
  simp only [Best,pullSum (List.Subset.refl v)]

#print axioms sums
#print axioms cost
end HistoryShape
end Envelope
