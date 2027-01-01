import PairwiseBeyond
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

def Down (vs : List Nat) (f : Energy) :=
  ∀ i∈vs, ∀ j∈vs, ∀ x, mixed f i j x≤0

def Below (vs : List Nat) (x y : Bits) :=
  ∀ k∈vs, x k=true → y k=true

theorem oneDown (h : Down vs f) (m : i∈vs) (q : j∈vs) (x : Bits) :
    marginal f i (setAt x j true)≤marginal f i (setAt x j false) := by
  have e := h i m j q x
  rw [← gradient,marginal] at e
  omega

theorem setSelf (x : Bits) (i : Nat) : setAt x i (x i)=x := by
  funext k;by_cases e : k=i <;> simp [setAt,e]

theorem setTwice (x : Bits) (i : Nat) (a b : Bool) :
    setAt (setAt x i a) i b=setAt x i b := by
  funext k;by_cases e : k=i <;> simp [setAt,e]

theorem diminishing (s : Supported vs f) (h : Down vs f) (m : i∈vs) (p : Below vs x y) :
    marginal f i y≤marginal f i x := by
  suffices ∀ us : List Nat, us⊆vs → (∀ k∈vs, k∉us → x k=y k) →
      marginal f i y≤marginal f i x from this vs (fun _ q => q) (fun _ r t => (t r).elim)
  intro us
  induction us generalizing x with
  | nil =>
    intro _ g
    exact Int.le_of_eq (supported s i x y (fun k t => g k t (by simp))).symm
  | cons j us ih =>
    intro q g
    have t : j∈vs := q List.mem_cons_self
    have d : marginal f i (setAt x j (y j))≤marginal f i x := by
      by_cases e : x j=y j
      · rw [← e,setSelf]
        exact Int.le_refl _
      have b := p j t
      have a : x j=false := by grind
      have c : y j=true := by grind
      have z := oneDown h m t x
      rw [← a,setSelf] at z
      rw [c]
      exact z
    apply Int.le_trans _ d
    apply ih
    · intro k r
      by_cases e : k=j
      · simp [setAt,e]
      simpa [setAt,e] using p k r
    · exact fun _ r => q (List.mem_cons_of_mem _ r)
    intro k r e
    by_cases b : k=j
    · simp [setAt,b]
    simp [setAt,b,g k r (by simp [b,e])]

#print axioms diminishing
end PairwiseCost
end Residual
end Alignment
end CutModel
