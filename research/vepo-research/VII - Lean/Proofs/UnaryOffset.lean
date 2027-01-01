import UnaryBuild
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

variable {M : Nat}

def Bounded (f : Energy) (M : Nat) :=
  ∀ x, -(M : Int)≤f x ∧ f x≤M

def adjust (M : Nat) (k z : Int) :=
  if z<0 then z+(k-M) else z-(k-M)

theorem square {p q r s : Int} (h : 2*(M : Int)<k)
    (a : k-M≤mag p ∧ mag p≤k+M) (b : k-M≤mag q ∧ mag q≤k+M)
    (c : k-M≤mag r ∧ mag r≤k+M) (d : k-M≤mag s ∧ mag s≤k+M)
    (e : p+q-r-s=0) :
    adjust M k p+adjust M k q-adjust M k r-adjust M k s=0 := by
  unfold mag at a b c d
  unfold adjust
  split at a <;> split at b <;> split at c <;> split at d <;>
    simp only [*, ite_true,ite_false] <;> omega

theorem compress (p : Absolute vs f k) (m : Bounded f M) (h : 2*(M : Int)<k) :
    Absolute vs f M := by
  obtain ⟨g,s,r,e⟩ := p
  have b (x : Bits) : k-M≤mag (g x) ∧ mag (g x)≤k+M := by
    rw [e]
    have := m x
    omega
  refine ⟨fun x => adjust M k (g x),?_,?_,?_⟩
  · exact fun x y l => congrArg (adjust M k) (s x y l)
  · intro i l j u x
    exact square h (b _) (b _) (b _) (b _) (r i l j u x)
  intro x
  have d := e x
  have := m x
  simp only [adjust,mag] at d ⊢
  split at d <;> simp only [*, ite_true] <;> split <;> omega

theorem boundedOffset (s : Supported vs f) (m : Bounded f M) :
    (∃ k, One f k) ↔ ∃ k, -(M : Int)≤k ∧ k≤2*(M : Int) ∧ One f k := by
  constructor
  · rintro ⟨k,p⟩
    by_cases h : 2*(M : Int)<k
    · exact ⟨M,by omega,by omega,(unaryLaw s).mpr (compress (forward s p) m h)⟩
    obtain ⟨g,_,_,e⟩ := forward s p
    specialize e Alternating.base
    have := m Alternating.base
    exact ⟨k,by unfold mag at e; split at e <;> omega,by omega,p⟩
  exact fun ⟨k,_,_,p⟩ => ⟨k,p⟩

#print axioms boundedOffset
end Unary
end Residual
end Alignment
end CutModel
