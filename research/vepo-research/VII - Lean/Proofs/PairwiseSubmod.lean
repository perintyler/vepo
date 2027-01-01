import PairwiseDown
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

theorem submodular (s : Supported vs f) (h : Down vs f) : Submod f := by
  intro x y
  suffices ∀ us : List Nat, us⊆vs → (∀ k∈vs, k∉us → x k=true → y k=true) →
      f (lo x y)+f (hi x y)≤f x+f y from this vs (fun _ m => m) (fun _ m n => (n m).elim)
  intro us
  induction us generalizing x with
  | nil =>
    intro _ p
    have a := s (lo x y) x (by intro k m;have := p k m (by simp);simp [lo];grind)
    have b := s (hi x y) y (by intro k m;have := p k m (by simp);simp [hi];grind)
    omega
  | cons i us ih =>
    intro q p
    have t : i∈vs := q List.mem_cons_self
    have r : us⊆vs := fun _ m => q (List.mem_cons_of_mem _ m)
    by_cases d : x i=true → y i=true
    · apply ih x r
      intro k m n
      by_cases a : k=i
      · subst k;exact d
      exact p k m (by simp [n,a])
    have a : x i=true := by grind
    have b : y i=false := by grind
    let z := setAt x i false
    have u : f (lo z y)+f (hi z y)≤f z+f y := by
      apply ih z r
      intro k m n
      by_cases e : k=i
      · simp [z,setAt,e]
      simpa [z,setAt,e] using p k m (by simp [e,n])
    have g := diminishing s h t (x:=x) (y:=hi x y)
      (fun k _ p => by simp [hi,p])
    have l : lo z y=lo x y := by
      funext k; by_cases e : k=i <;> simp [z,setAt,lo,e,b]
    have c : hi z y=setAt (hi x y) i false := by
      funext k; by_cases e : k=i <;> simp [z,setAt,hi,e,b]
    have w : hi x y i=true := by simp [hi,a]
    have xx := setSelf x i
    have yy := setSelf (hi x y) i
    rw [a] at xx
    rw [w] at yy
    rw [marginal,marginal,xx,yy] at g
    rw [l,c] at u
    unfold z at u
    omega

theorem down (p : Submod f) (vs : List Nat) : Down vs f := by
  intro i _ j _ x
  have e := p (corner i j false true x) (corner i j true false x)
  have a : lo (corner i j false true x) (corner i j true false x)=corner i j false false x := by
    funext k;by_cases u : k=i <;> by_cases v : k=j <;> simp [lo,corner,u,v]
  have b : hi (corner i j false true x) (corner i j true false x)=corner i j true true x := by
    funext k;by_cases u : k=i <;> by_cases v : k=j <;> simp [hi,corner,u,v]
  rw [a,b] at e
  unfold mixed
  omega

theorem downLaw (s : Supported vs f) : Submod f ↔ Down vs f := ⟨fun p => down p vs,submodular s⟩

#print axioms downLaw
end PairwiseCost
end Residual
end Alignment
end CutModel
