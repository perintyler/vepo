import PosteriorStrict
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X] {i j : I} {x y : X}

noncomputable def loss (i : I) (a b : Nat) (k : I) (z : Bool) : Int :=
  if k=i then (if z then a else 0) else (if z then 0 else b)

theorem two (m : i∈is) (r : j∈is) (h : i≠j) (a b : Nat) (t : X → Bool) :
    risk obs [i,j] (loss i a b) t=add (keys is obs)
      (fun z => if t z then ((obs i).count z:Int)*a else ((obs j).count z:Int)*b) := by
  simp only [risk,add,Int.add_zero]
  rw [over (Seed.unique _ _) (covers m obs),over (Seed.unique _ _) (covers r obs),← addBoth]
  apply addExt
  intro x _
  cases t x <;> simp [loss,Ne.symm h]

def binary (is : List I) (obs : I → List X) (key : X → K) :=
  ∀ i∈is, ∀ j∈is, i≠j → ∀ a, 0<a → a≤(obs j).length →
    ∀ b, 0<b → b≤(obs i).length → ∀ t : X → Bool, ∃ u : K → Bool,
      risk obs [i,j] (loss i a b) (u ∘ key)≤risk obs [i,j] (loss i a b) t

theorem twoCounts (h : x≠y) (xs : List X) : xs.count x+xs.count y≤xs.length := by
  induction xs with
  | nil => simp
  | cons z xs ih =>
    rw [List.count_cons,List.count_cons,List.length_cons]
    simp only [beq_iff_eq]
    split <;> split <;> grind

theorem bound (p : binary is obs key) (m : i∈is) (r : j∈is) (e : key x=key y) :
    (obs i).count y*(obs j).count x≤(obs i).count x*(obs j).count y := by
  apply Nat.le_of_not_gt
  intro w
  have d : i≠j := by
    rintro rfl
    rw [Nat.mul_comm] at w
    omega
  have l : x∈keys is obs := covers r obs (List.count_pos_iff.mp
    (Nat.pos_of_mul_pos_right (by rw [Nat.mul_comm];omega : 0<(obs j).count x*(obs i).count y)))
  have k : y∈keys is obs := covers m obs (List.count_pos_iff.mp
    (Nat.pos_of_mul_pos_right (by omega : 0<(obs i).count y*(obs j).count x)))
  let a := (obs j).count x+(obs j).count y
  let b := (obs i).count x+(obs i).count y
  let A := fun z => ((obs i).count z:Int)*a
  let B := fun z => ((obs j).count z:Int)*b
  have wx : A x<B x := by
    simp only [A,B,← Int.natCast_mul,Int.ofNat_lt]
    unfold a b
    grind
  have wy : B y<A y := by
    simp only [A,B,← Int.natCast_mul,Int.ofNat_lt]
    unfold a b
    grind
  have ne : x≠y := by rintro rfl;omega
  have pa : 0<a := by
    have := Nat.pos_of_mul_pos_left (by omega : 0<(obs i).count y*(obs j).count x)
    unfold a;omega
  have pb : 0<b := by
    have := Nat.pos_of_mul_pos_right (by omega : 0<(obs i).count y*(obs j).count x)
    unfold b;omega
  obtain ⟨u,v⟩ := p i m j r d a pa (twoCounts ne _) b pb (twoCounts ne _)
    (fun z => decide (A z<B z))
  rw [two m r d,two m r d] at v
  simp only [Function.comp_apply,decide_eq_true_eq] at v
  exact Int.not_le.mpr (optimum l k wx wy e u) v

#print axioms bound
end Posterior
end Occupancy
