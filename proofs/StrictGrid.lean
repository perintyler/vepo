import PortScores
namespace Envelope
namespace FixedProbe

def amount (K s : Nat) := (K+1)*s/K+1
def ask (B K : Nat) (w : Word) (s : Nat) :=
  mix B K ((many w (K+1)).take (amount K s)) ((many w (K+1)).drop (amount K s))

variable {I : Nat → Prop} {H : Row} {B K c n s : Nat} {w : Word}

theorem gap (p : 0 < K) (s : Nat) :
    (K+1)*s < K*amount K s ∧ K*amount K s < (K+1)*(s+1) := by
  unfold amount
  refine ⟨Nat.lt_mul_div_succ _ p,?_⟩
  have := Nat.mul_div_le ((K+1)*s) K
  rw [Nat.mul_succ,Nat.mul_succ]
  omega

theorem inside (h : s < K*w.length) :
    0 < amount K s ∧ amount K s < (many w (K+1)).length := by
  have p : 0 < K := by cases K <;> simp_all
  have l := Nat.mul_le_mul_left (K+1) h
  change (K+1)*(s+1) ≤ _ at l
  have u := Nat.lt_of_lt_of_le (gap p s).2 l
  rw [Nat.mul_left_comm (K+1) K] at u
  rw [copies]
  exact ⟨Nat.zero_lt_succ _,(Nat.mul_lt_mul_left p).mp u⟩

theorem arity (B K : Nat) (w : Word) (s : Nat) :
    (ask B K w s).length = (K+1)*w.length := by
  unfold ask mix
  simp only [List.length_append,List.length_map,List.length_take,List.length_drop,copies]
  omega

theorem freshOnly (o : Over I w) :
    Over (bank I B K).fresh (ask B K w s) := by
  intro i m
  obtain a|a := List.mem_append.mp m
  · obtain ⟨x,t,rfl⟩ := List.mem_map.mp a
    exact .inr ⟨true,x,over o (K+1) x ((List.take_sublist _ _).subset t),rfl⟩
  · obtain ⟨x,t,rfl⟩ := List.mem_map.mp a
    exact .inr ⟨false,x,over o (K+1) x ((List.drop_sublist _ _).subset t),rfl⟩

theorem charges (h : Bound I H B) (o : Over I w) (l : s < K*w.length) :
    Sum (Path (bank I B K) H) (ask B K w s) c n ↔
      (c=B ∧ n=(K+1)*w.length+K*amount K s) ∨
      (c<B ∧ ∃ m, Sum H (many w (K+1)) c m ∧ n=(K+1)*w.length+m) := by
  obtain ⟨a,b⟩ := inside l
  have x : Over I ((many w (K+1)).take (amount K s)) :=
    fun i m => over o _ i ((List.take_sublist _ _).subset m)
  have y : Over I ((many w (K+1)).drop (amount K s)) :=
    fun i m => over o _ i ((List.drop_sublist _ _).subset m)
  have g : ((many w (K+1)).take (amount K s)).length = amount K s := by
    rw [List.length_take,Nat.min_eq_left (Nat.le_of_lt b)]
  rw [ask,mixed h x y (by omega) (by rw [List.length_drop];omega),List.take_append_drop,
    g,copies]

#print axioms gap
#print axioms charges
end FixedProbe
end Envelope
