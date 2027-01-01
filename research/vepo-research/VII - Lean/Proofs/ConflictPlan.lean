import ConflictGraph
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

def Live (m : Nat) (E : Nat → Nat → Prop) (D : Nat → Prop) (xs : Word) (ps : List Pair) :=
  Cover xs 1 ps ∧ Work m E xs ps ∧ ∀ i ∈ xs, D i → 2 ≤ hits i ps

def width (l h : Nat) := max (max l (h+(l+1)/2)) (if h=0 then 0 else 2)

inductive Plan (E : Nat → Nat → Prop) (D : Nat → Prop) : Word → Nat → Prop
  | stop {xs : Word} (b : Nat → Bool) :
      (∀ i ∈ xs, D i → b i=false) →
      Plan E D xs (width (xs.filter b).length (xs.filter (fun i => !b i)).length)
  | step {xs : Word} {i j n : Nat} :
      i ∈ xs → j ∈ xs → i≠j → ¬D i → ¬D j → ¬E i j → ¬E j i →
      Plan E D (Classes.delete xs i j) n → Plan E D xs (n+1)

theorem peel {p : Pair} {us vs : List Pair}
    (r : Guaranteed.touched i p) (t : Guaranteed.touched j p) (z : i≠j)
    (d : xs.Nodup) (h : Live m E D xs (us++p::vs)) :
    Live m E D (Classes.delete xs i j) (us++vs) := by
  have u (x) (g : x ∈ Classes.delete xs i j) : x≠p.1 ∧ x≠p.2 := by
    have := (Classes.rest d).mp g
    unfold Guaranteed.touched at *
    grind
  have eq (x) (g : x ∈ Classes.delete xs i j) : hits x (us++p::vs)=hits x (us++vs) := by
    have := u x g
    rw [add,hits,add]
    grind
  refine ⟨fun x g => (eq x g) ▸ h.1 x ((Classes.rest d).mp g).2.2,?_,?_⟩
  · intro x g y w e
    have f := h.2.1 _ ((Classes.rest d).mp g).2.2 _ ((Classes.rest d).mp w).2.2 e
    have b := u _ g
    have c := u _ w
    have same : oracle m x p = oracle m y p := by simp [oracle,bit,b.1,b.2,c.1,c.2]
    rw [Guaranteed.plus,gap,ite_eq_left same] at f
    rw [Guaranteed.plus]
    omega
  intro x g v
  rw [← eq x g]
  exact h.2.2 x ((Classes.rest d).mp g).2.2 v

theorem sizes (xs : Word) (b : Nat → Bool) :
    (xs.filter b).length+(xs.filter (fun i => !b i)).length=xs.length := by
  induction xs with
  | nil => rfl
  | cons i xs ih => cases e : b i <;> simp [e] <;> omega

#print axioms peel
end Conflicts
end Envelope
