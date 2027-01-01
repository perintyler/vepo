import BinaryUniversal
import SuffixAdditive
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

variable {vs : List Nat} {f : Energy} {i j : Nat}

def EvenMixed (vs : List Nat) (f : Energy) :=
  ∀ i∈vs, ∀ j∈vs, ∀ x, mixed f i j x % 2=0

def ParityFormula (f : Energy) :=
  ∃ k : Int, ∃ ls : Clause, ∀ x, f x % 2=(k+count x ls)%2

def Real (f : Energy) :=
  ∃ t : Word, ∃ ss : List Site, ∃ k : Int, ∀ x, energy t ss x=k+f x

def Binary (f : Energy) :=
  ∃ cs : Formula, ∃ us : Clause, ∃ k : Int, ∀ x,
    energy (target cs.length) (file cs us) x=k+f x

theorem anyMenu (p : Real f) (vs : List Nat) : EvenMixed vs f := by
  obtain ⟨t,ss,k,g⟩ := p
  intro i _ j _ x
  have h := cancel t ss i j x
  unfold mixed at h ⊢
  simp only [g] at h
  omega

theorem unchanged (h : ∀ x, mixed f i j x %2=0) (b : Bool) (x : Bits) :
    marginal f i (setAt x j b)%2=marginal f i x%2 := by
  have t : setAt x j (x j)=x := by funext k; simp [setAt];grind
  conv => rhs; rw [← t]
  specialize h x
  unfold mixed at h
  change (f (corner i j true b x)-f (corner i j false b x))%2=
    (f (corner i j true (x j) x)-f (corner i j false (x j) x))%2
  cases b <;> cases e : x j <;> omega

theorem constantSlope (s : Supported vs f) (h : EvenMixed vs f) (m : i∈vs)
    (x y : Bits) : marginal f i x%2=marginal f i y%2 := by
  apply editAll (P:=fun _ => False) (vs:=vs) (f:=fun z => marginal f i z%2)
    (x:=x) (y:=y)
  · intro a b d
    have e (z : Bool) : f (setAt a i z)=f (setAt b i z) :=
      s _ _ (fun k n => by simp [setAt,d k n])
    simp only [marginal,e]
  · exact fun j n _ => unchanged (h i m j n)
  exact fun _ _ p => p.elim

#print axioms constantSlope
end Alternating
end Residual
end Alignment
end CutModel
