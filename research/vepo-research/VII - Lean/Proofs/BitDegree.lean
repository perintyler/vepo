import BitComparator
namespace Multilinear

variable {m n b k : Nat} {f g : Signal} {x y : Word}

def weight (b : Nat) : Rat := (-1 : Rat)^b * 2^(b-1)

theorem sign (b : Nat) : top (2*b) (test b)=weight b := by
  induction b with
  | zero => change (1 : Rat)=weight 0;unfold weight;grind
  | succ b ih =>
    rw [casesTop,ih]
    cases b with
    | zero => change (0 : Rat)-weight 0-(weight 0-1)=weight 1;unfold weight;grind
    | succ b =>
      rw [show 2*(b+1)=2*b+1+1 by omega,constant,constant]
      simp only [weight,Nat.add_sub_cancel,Rat.pow_succ]
      grind

theorem nonzero (b : Nat) : weight b≠0 := by
  have p (x : Rat) (h : x≠0) (n : Nat) : x^n≠0 := by
    induction n with
    | zero => rw [Rat.pow_zero];decide
    | succ n ih => rw [Rat.pow_succ];grind
  have := p (-1) (by decide) b
  have := p 2 (by decide) (b-1)
  unfold weight
  grind

theorem maximal (n : Nat) (f : Signal) (p : top n f≠0) (k : Nat) :
    degreeLE n k f ↔ n≤k := by
  rw [degreeLaw]
  constructor
  · intro h
    exact Nat.le_of_not_gt (fun a => p (h _ List.length_replicate (by simpa using a)))
  intro h s m v
  have := List.count_le_length (l:=s) (a:=true)
  omega

theorem comparatorDegree (b k : Nat) : degreeLE (2*b) k (test b) ↔ 2*b≤k :=
  maximal _ _ (by rw [sign];exact nonzero _) _

theorem twoBits : top 4 (test 2)=2 := by
  rw [show 4=2*2 from rfl,sign]
  unfold weight;grind

#print axioms comparatorDegree
#print axioms twoBits
end Multilinear
