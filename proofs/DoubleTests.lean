import DoubleScores
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

theorem leftTest (p : Pair m i j) :
    Picks (graph m a i j) (three m) (sink m i) ↔ a≠i := by
  have c : candidate m i := .inr (.inr (leftPrivate p))
  have y : Sum (graph m a i j) (three m) (sink m (Scalar.A m)) 6 := by
    apply (threeCost p (.inl rfl)).mpr
    refine ⟨.inl (.inl rfl),?_⟩
    unfold zFee yFee Scalar.fee Scalar.A Scalar.B
    grind
  constructor
  · rintro ⟨_,n,s,b⟩ rfl
    have h := b _ _ y
    have g := ((threeCost p c).mp s).2
    unfold Before zFee yFee Scalar.fee Scalar.B Pair at *
    grind
  intro t
  refine ⟨by simp [three],6,(threeCost p c).mpr ?_,fun d n z => ?_⟩
  · refine ⟨.inl (.inr (.inr ⟨leftPrivate p,rfl⟩)),?_⟩
    unfold zFee yFee Scalar.fee Scalar.B Pair at *
    grind
  obtain ⟨k,rfl,u⟩ := shared p z
  have h := (threeCost p u).mp z
  unfold Before sink eligibleAt zFee yFee Scalar.fee Scalar.B Scalar.A Pair at *
  grind

theorem rightTest (p : Pair m i j) :
    Picks (graph m a i j) (allFive m j) (sink m j) ↔ a≠j := by
  have c : candidate m j := .inr (.inr (rightPrivate p))
  have y : Sum (graph m a i j) (allFive m j) (sink m (Scalar.A m)) 10 := by
    apply (fiveCost p (.inl rfl)).mpr
    refine ⟨.inl rfl,?_⟩
    unfold zFee yFee Scalar.fee Scalar.A Scalar.B
    grind
  constructor
  · rintro ⟨_,n,s,b⟩ rfl
    have h := b _ _ y
    have g := ((fiveCost p c).mp s).2
    unfold Before zFee yFee Scalar.fee Scalar.B Pair at *
    grind
  intro t
  refine ⟨by simp [allFive],10,(fiveCost p c).mpr ?_,fun d n z => ?_⟩
  · refine ⟨.inr (.inr ⟨rightPrivate p,rfl⟩),?_⟩
    unfold zFee yFee Scalar.fee Scalar.B Pair at *
    grind
  obtain ⟨k,rfl,u⟩ := shared p z
  have h := (fiveCost p u).mp z
  unfold Before sink eligibleAt zFee yFee Scalar.fee Scalar.B Scalar.A Pair at *
  grind

theorem answers (p : Pair m i j) (a : Nat) :
    let r := observe m a (trial m i j)
    r.1=three m ∧ (r.2.1 (sink m j) ↔ a≠j) ∧ (r.2.2 (sink m i) ↔ a≠i) := by
  have v := good p
  have z : Allowed m (trial m i j) := ⟨v.1,v.2.1,v.2.2.1⟩
  simp only [observe,ite_eq_left z]
  change maxima (graph m a i j) (allFive m j)=_ ∧ _ ∧ _
  rw [maximal p]
  refine ⟨rfl,rightTest p,?_⟩
  change Picks (graph m a i j) (maxima (graph m a i j) (allFive m j)) (sink m i) ↔ _
  rw [maximal p,leftTest p]

#print axioms answers
end DoubleQuery
end Envelope
