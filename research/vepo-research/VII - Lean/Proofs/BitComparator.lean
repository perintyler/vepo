import BitTensor
namespace Multilinear

variable {m n b k : Nat} {f g : Signal} {x y : Word}

open Comparator.Literal

def side (r : Bool) : Word → Word
  | a::b::x => (if r then b else a)::side r x
  | _ => []

theorem width (r : Bool) (x : Word) (p : x.length=2*b) : (side r x).length=b := by
  induction b generalizing x with
  | zero =>
    have e : x=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst x;rfl
  | succ b ih =>
    match x with
    | [] => simp at p
    | [_] => simp at p;omega
    | _::_::t =>
      rw [side,List.length_cons,ih t (by simp at p;omega)]

def total (x : Word) := choices (side false x)+choices (side true x)

def test (b : Nat) : Signal := fun x => if total x<2^b then 1 else 0

theorem pair (x : Word) (p : x.length=2*b) (r s : Bool) :
    total (r::s::x)=total x+(if r then 2^b else 0)+(if s then 2^b else 0) := by
  simp [total,side,choices,width _ x p]
  omega

theorem small (x : Word) (p : x.length=2*b) : total x<2^(b+1) := by
  have l := bound (side false x)
  have r := bound (side true x)
  rw [width _ _ p] at l r
  rw [total,Nat.pow_succ]
  omega

theorem diffEq {a b c d : Rat} (p : a=c) (q : b=d) : a-b=c-d := by rw [p,q]

theorem casesTop (b : Nat) :
    top (2*(b+1)) (test (b+1))=
      (top (2*b) (fun _ => 0) - top (2*b) (test b)) -
      (top (2*b) (test b) - top (2*b) (fun _ => 1)) := by
  rw [Nat.mul_succ,step,step,step]
  apply diffEq
  · apply diffEq
    · apply congrTop
      intro x p
      simp only [branch,test,pair x p,Nat.pow_succ]
      simp
      omega
    apply congrTop
    intro x p
    simp only [branch,test,pair x p,Nat.pow_succ]
    simp
    split <;> split <;> first | rfl | omega
  apply diffEq
  · apply congrTop
    intro x p
    simp only [branch,test,pair x p,Nat.pow_succ]
    simp
    split <;> split <;> first | rfl | omega
  apply congrTop
  intro x p
  simp [branch,test,pair x p,small x p]

#print axioms casesTop
end Multilinear
