import UnaryCorners
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

open Alternating

def exampleFile : List Site := [⟨0,[b],[a]⟩,⟨1,[a],[b]⟩]

theorem twoRecords (x : Bits) :
    energy [a,b] exampleFile x=missing 2 x := by
  simp only [energy,exampleFile,renderStep,Site.word,missing]
  cases x 0 <;> cases x 1 <;> rfl

theorem separate : Real (missing 2) ∧ ¬∃ k, One (missing 2) k := by
  refine ⟨⟨_,exampleFile,0,fun x => (twoRecords x).trans (Int.zero_add _).symm⟩,?_⟩
  exact fun ⟨_,p⟩ => impossible (by decide) p

theorem singleton {i : Nat} (s : Supported [i] f) : ∃ k, One f k := by
  let k : Int := max (-f base) (-f (point i))
  refine ⟨k,make (fun _ => f (point i)-f base) [i] (k+f base) ?_⟩
  intro x
  cases h : x i
  · have e : f x=f base := s _ _ (by simp [base,h])
    rw [e]
    simp [lin,h,mag,k]
    omega
  have e : f x=f (point i) := s _ _ (by simp [point,setAt,h])
  rw [e]
  simp [lin,h,mag,k]
  split <;> omega

def triple (x : Bits) : Int := if x 0 && x 1 && x 2 then 2 else 0

theorem noTriple : ¬∃ k, One triple k := by
  have s : Supported [0,1,2] triple := by
    intro x y h
    rw [triple,triple,h 0 (by simp),h 1 (by simp),h 2 (by simp)]
  rw [← complete s]
  decide

#print axioms separate
#print axioms singleton
#print axioms noTriple
end Unary
end Residual
end Alignment
end CutModel
