import UnaryOffset
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

open Alternating
variable {M : Nat}

def signed (s : Bool) (u : Int) := if s then -u else u

theorem signs {z u : Int} (h : mag z=u) :
    signed (decide (z<0)) u=z := by
  by_cases e : z<0 <;> simp [mag,signed,e] at h ⊢ <;> omega

def point (i : Nat) := setAt base i true

def constant (f : Energy) (k : Int) (b : Bool) := signed b (k+f base)
def slope (f : Energy) (k : Int) (b : Bool) (z : Bits) (i : Nat) :=
  signed (z i) (k+f (point i))-constant f k b

def candidate (vs : List Nat) (f : Energy) (k : Int) (b : Bool) (z : Bits) :=
  fun x => constant f k b+lin (slope f k b z) vs.eraseDups x

def test (vs : List Nat) (f : Energy) (k : Int) (b : Bool) (z : Bits) :=
  (guesses vs).all fun x => decide (mag (candidate vs f k b z x)=k+f x)

theorem valid (s : Supported vs f) {b : Bool} {z : Bits} (h : test vs f k b z=true) :
    One f k := by
  apply make (slope f k b z) vs.eraseDups (constant f k b)
  intro x
  obtain ⟨y,m,d⟩ := guess vs x
  have e := locally (slope f k b z) vs.eraseDups (constant f k b) x y
    (fun i a => (d _ (List.mem_eraseDups.mp a)).symm)
  have u : mag (candidate vs f k b z y)=k+f y :=
    decide_eq_true_eq.mp (List.all_eq_true.mp h _ m)
  rw [s y x d] at u
  exact (congrArg mag e).trans u

theorem witnesses (p : Absolute vs f k) :
    ∃ b, ∃ z∈guesses vs, test vs f k b z=true := by
  obtain ⟨g,h,r,e⟩ := p
  let b := decide (g base<0)
  obtain ⟨z,m,d⟩ := guess vs (fun i => decide (g (point i)<0))
  have a : constant f k b=g base := signs (e base)
  have c (i : Nat) (l : i∈vs) : slope f k b z i=weight g i := by
    have v : setAt base i false=base := by funext j; simp [base,setAt]
    rw [slope,d i l,signs (e (point i)),a,weight,marginal,v]
    rfl
  refine ⟨b,z,m,List.all_eq_true.mpr ?_⟩
  intro x _
  apply decide_eq_true
  have u : candidate vs f k b z x=fitLine g vs x := by
    rw [candidate,fitLine,a]
    apply congrArg (g base+·)
    exact congrArg List.sum (List.map_congr_left (fun i l => by rw [c i (List.mem_eraseDups.mp l)]))
  rw [u,recover h r,e]

#print axioms valid
#print axioms witnesses
end Unary
end Residual
end Alignment
end CutModel
