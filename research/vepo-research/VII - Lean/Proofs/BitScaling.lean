import BitFiles
namespace Multilinear

variable {m n b k : Nat} {f g : Signal} {x y : Word}

open Comparator.Literal

theorem scaledTop (bs : List Nat) (h : ∀ b∈bs, b≤m) :
    top (2*bs.sum) (fun x => bit (clean (2^m) (scaled m bs x)))=signed bs := by
  simp only [scaledLaw bs h,productTop]

theorem tooShort (x : Word) (p : x.length=2*b) (q : b<m) :
    clean (2^m) (zeroes (choices (side false x)) ++ zeroes (choices (side true x))) := by
  rw [together]
  have h := last (2^m-1) (total x)
  rw [Comparator.levels] at h
  exact h.mpr (Nat.lt_of_lt_of_le (small x p)
    ((Nat.pow_le_pow_iff_right (by decide : 1<2)).mpr q))

theorem broken (b : Nat) :
    top (2*(b+1)) (fun x => bit (clean (2^(b+2))
      (zeroes (choices (side false x)) ++ zeroes (choices (side true x)))))=0 := by
  refine Eq.trans (congrTop (g:=fun _ => 1) ?_) ?_
  · intro x p
    exact ite_eq_left (tooShort x p (Nat.lt_succ_self _))
  rw [Nat.mul_succ,constant]

#print axioms scaledTop
#print axioms broken
end Multilinear
