import Observer
namespace Envelope
namespace FixedProbe
variable {H : Row} {w u v : Word} {c d m n : Nat} {I : Nat → Prop}

theorem add :
    Sum H (u++v) c n ↔ ∃ a b, Sum H u c a ∧ Sum H v c b ∧ n=a+b := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons x xs ih =>
    simp only [List.cons_append,Sum,ih]
    constructor
    · rintro ⟨i,_,h,⟨a,b,p,q,rfl⟩,rfl⟩
      exact ⟨i+a,b,⟨i,a,h,p,rfl⟩,q,by omega⟩
    · rintro ⟨_,b,⟨i,a,h,p,rfl⟩,q,rfl⟩
      exact ⟨i,a+b,h,⟨a,b,p,q,rfl⟩,by omega⟩

def many (w : Word) : Nat → Word
  | 0 => []
  | k+1 => w ++ many w k

theorem copies (k : Nat) : (many w k).length = k*w.length := by
  induction k with
  | zero => simp [many]
  | succ k ih => simp only [many,List.length_append,ih,Nat.succ_mul]; omega

theorem over (o : Over I w) (k : Nat) : Over I (many w k) := by
  induction k with
  | zero => simp [many,Over]
  | succ k ih =>
    intro i h
    exact (List.mem_append.mp h).elim (o i) (ih i)

theorem repeatedSum (s : Sum H w c n) (k : Nat) : Sum H (many w k) c (k*n) := by
  induction k with
  | zero => simp [many,Sum]
  | succ k ih =>
    rw [many]
    exact add.mpr ⟨n,_,s,ih,by rw [Nat.succ_mul,Nat.add_comm]⟩

theorem unscale {k : Nat} (pos : 0 < k) (s : Sum H (many w k) c n) :
    ∃ m, Sum H w c m ∧ k*m ≤ n := by
  cases k with
  | zero => omega
  | succ k =>
    rw [many] at s
    obtain ⟨a,b,h,u,rfl⟩ := add.mp s
    obtain ⟨m,l,t⟩ := least (p:=Sum H w c) ⟨a,h⟩
    have bound (j z : Nat) (p : Sum H (many w j) c z) : j*m ≤ z := by
      induction j generalizing z with
      | zero => simp
      | succ j ih =>
        rw [many] at p
        obtain ⟨x,y,r,w,rfl⟩ := add.mp p
        rw [Nat.succ_mul]
        have := ih _ w
        have := t _ r
        omega
    exact ⟨m,l,by rw [Nat.succ_mul];have := t a h;have := bound k b u;omega⟩

#print axioms unscale
end FixedProbe
end Envelope
