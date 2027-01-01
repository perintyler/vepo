import BudgetCommon
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

variable {D : Nat → Nat} {b' : Bool}

theorem oldSum (h : Bound I H B) (o : Over I w) (l : c<B) :
    Sum (Path (rails I B k a D) H) (w.map (tip B k)) c n ↔
    ∃ t, Sum H w c t ∧ n=t+w.length := by
  induction w generalizing n with
  | nil => simp [Sum]
  | cons x w ih =>
    have v : Over I w := fun _ y => o _ (List.mem_cons_of_mem _ y)
    simp only [List.map_cons,Sum,oldTip h (o x (by simp)) l,ih v,List.length_cons]
    constructor
    · rintro ⟨_,_,⟨u,p,rfl⟩,⟨t,q,rfl⟩,rfl⟩
      exact ⟨u+t,⟨u,t,p,q,rfl⟩,by omega⟩
    rintro ⟨_,⟨u,t,p,q,rfl⟩,rfl⟩
    exact ⟨u+1,t+w.length,⟨u,p,rfl⟩,⟨t,q,rfl⟩,by omega⟩

def total (k : Nat) (D : Nat → Nat) (w : Word) :=
  (w.map fun x => min k (D x)).sum

theorem rootSum (h : Bound I H B) (o : Over I w) :
    Sum (Path (rails I B k a D) H) (w.map (tip B k)) B n ↔
    n=total k D w+w.length := by
  induction w generalizing n with
  | nil => simp [total,Sum]
  | cons x w ih =>
    have v : Over I w := fun _ y => o _ (List.mem_cons_of_mem _ y)
    simp only [List.map_cons,Sum,rootTip h (o x (by simp)),ih v,List.length_cons]
    simp [total]; omega

theorem matchTotal (p : Best H w c n) : total n (fun x => Copies.dist H x c) w=n := by
  have q : ∀ {v t}, Sum H v c t → t≤n →
      total n (fun x => Copies.dist H x c) v=Copies.cost H v c := by
    intro v
    induction v with
    | nil => intros;rfl
    | cons x v ih =>
      rintro _ ⟨i,j,h,y,rfl⟩ l
      have e := (Copies.shortest ⟨i,h⟩).2 i h
      have u := ih y (by omega)
      simp only [total,Copies.cost,List.map_cons,List.sum_cons] at u ⊢
      rw [u,Nat.min_eq_right (show Copies.dist H x c ≤ n by omega)]
  rw [q p.1 (Nat.le_refl _)]
  have a := Copies.lower p.1
  have b := p.2 _ _ (Copies.realize (Copies.common p.1))
  unfold Before at b
  omega

#print axioms oldSum
#print axioms rootSum
#print axioms matchTotal
end HistoryCaps
end Envelope
