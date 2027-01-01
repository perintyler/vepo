import GuaranteedTriple
namespace Envelope
namespace Guaranteed
open FixedLoss PairOracle
variable {Q R : Type} {m a b i j n k : Nat} {ps : List Pair} {xs : Word}

def suite : Word → List Pair
  | [] => []
  | [x] => [(x,x)]
  | [x,y] => [(x,x),(y,y)]
  | x::y::z::xs => (x,y)::(x,z)::suite xs

theorem suiteLaw (xs : Word) (s : ∀ i ∈ xs, Scalar.privateID m i) :
    Good m xs (suite xs) ∧ (suite xs).length=(2*xs.length+2)/3 := by
  induction xs using suite.induct with
  | case1 => exact ⟨⟨by simp [Cover],by simp⟩,rfl⟩
  | case2 x => exact ⟨one _ _,by simp [suite]⟩
  | case3 x y =>
    exact ⟨combine (by grind) (by grind) (one m x) (one m y),by simp [suite]⟩
  | case4 x y z xs ih =>
    have t : ∀ i ∈ xs, Scalar.privateID m i := by grind
    have u : ∀ i ∈ [x,y,z], Scalar.privateID m i := by grind
    refine ⟨combine u t (triple _ _ _ u) (ih t).1,?_⟩
    simp only [suite,List.length_cons,(ih t).2]
    omega

def questions (m : Nat) := if m≤1 then [] else suite (PrivateQuery.labels m)

theorem ready (m : Nat) :
    Separated m (oracle m) (questions m) ∧ (questions m).length=cost m := by
  unfold questions cost
  split
  · constructor
    · intro i p j r e
      unfold Scalar.privateID at *
      omega
    rfl
  obtain ⟨h,g⟩ := suiteLaw (PrivateQuery.labels m) (m:=m) (fun _ v => PrivateQuery.listed.mp v)
  exact ⟨fun i p j r => h.2 i (PrivateQuery.listed.mpr p) j (PrivateQuery.listed.mpr r),
    by simpa [PrivateQuery.labels] using g⟩

theorem optimum (m k : Nat) :
    (∃ qs, Identifies m (Target.observe m) qs ∧ qs.length ≤ k) ↔ cost m ≤ k := by
  constructor
  · rintro ⟨qs,h,b⟩
    have y := translated (simpler m) _ _ (fun _ u => reduce u) ((distance _ _).mp h)
    exact Nat.le_trans (lowerBound y) (by simpa using b)
  intro g
  have z := translated (richer m) _ _ (fun a _ => produce m a) (ready m).1
  exact ⟨_,(distance _ _).mpr z,by rw [List.length_map,(ready m).2];exact g⟩

#print axioms optimum
end Guaranteed
end Envelope
