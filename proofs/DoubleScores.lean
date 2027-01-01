import DoublePrices
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

theorem topCost (p : Pair m i j) (c : candidate m k) :
    graph m a i j (top m) (sink m k) n ↔
    (eligibleAt m i k ∨ eligibleAt m j k) ∧ n=yFee m a k+1 := by
  have z : sink m k ≠ top m := by
    unfold candidate Scalar.A Scalar.B Scalar.privateID at c
    unfold sink top N
    omega
  simp [topPrice p,z]

theorem threeCost (p : Pair m i j) (c : candidate m k) :
    Sum (graph m a i j) (three m) (sink m k) n ↔
      (eligibleAt m i k ∨ eligibleAt m j k) ∧ n=2*zFee m a k+yFee m a k+1 := by
  simp only [three,Sum,topCost p c,zPrice p (Or.inl rfl),zPrice p (Or.inr rfl),c,true_and]
  grind

theorem fiveCost (p : Pair m i j) (c : candidate m k) :
    Sum (graph m a i j) (allFive m j) (sink m k) n ↔
      eligibleAt m j k ∧ n=3*zFee m a k+2*yFee m a k+1 := by
  have h : Scalar.privateID m j := ⟨Nat.lt_of_lt_of_le p.1 p.2.1,p.2.2⟩
  have v := (Pool.eligible h).1
  have r (d : Nat) : graph m a i j j (sink m k) d ↔ eligibleAt m j k ∧ d=yFee m a k :=
    (old p v).trans (yPrice h)
  simp only [allFive,Sum,topCost p c,zPrice p (Or.inl rfl),zPrice p (Or.inr rfl),c,true_and,r]
  grind

theorem leftPrivate (p : Pair m i j) : Scalar.privateID m i :=
  ⟨p.1,Nat.le_trans p.2.1 p.2.2⟩
theorem rightPrivate (p : Pair m i j) : Scalar.privateID m j :=
  ⟨Nat.lt_of_lt_of_le p.1 p.2.1,p.2.2⟩

#print axioms fiveCost
end DoubleQuery
end Envelope
