import AdaptiveMask
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive

namespace SupportGap
open Sharp
variable {us : List Nat} {p : Plan} {n k : Nat} {g : Energy}

def dot (u w a b : Bool) : Int :=
  if a=u ∧ b=w then (if u=w then -1 else 1) else 0

theorem dotDown (u w a b c d : Bool) :
    dot u w (a && c) (b && d)+dot u w (a || c) (b || d) ≤
      dot u w a b+dot u w c d := by
  cases u <;> cases w <;> cases a <;> cases b <;> cases c <;> cases d <;> decide

def pairAt (v : Bits) (j k : Nat) : Energy :=
  fun x => dot (v j) (v k) (x j) (x k)

theorem dotEasy (v : Bits) (j k : Nat) : Easy (pairAt v j k) :=
  ⟨⟨[⟨j,k,dot (v j) (v k)⟩],by funext x;simp [price,pairAt]⟩,
    fun x y => dotDown ..⟩

theorem cornerMatch (v : Bits) (e : j≠k) (ls : List Nat) (a b : Bool) :
    mask ls v (pairAt v j k) (corner j k a b v)=dot (v j) (v k) a b := by
  have z : pairAt v j k (corner j k a b v)=dot (v j) (v k) a b := by
    simp [pairAt,corner,Ne.symm e]
  rw [mask,z]
  split
  · rfl
  rename_i q
  by_cases u : a=v j ∧ b=v k
  · have h : corner j k a b v=v := by
      funext i
      by_cases c : i=j <;> by_cases d : i=k <;> simp_all [corner]
    simp [h] at q
  simp [dot,u]

theorem testMask (m : i∈us) (a : i≠j) (b : i≠k) (e : j≠k) :
    (change v i j k).eval (mask us v (pairAt v j k))= -1 := by
  have h (c d : Bool) :
      mask us v (pairAt v j k) (corner j k c d (setAt v i (!v i)))=0 := by
    rw [mask]
    split
    · rename_i z
      have := List.all_eq_true.mp z i m
      simp [corner,setAt,a,b] at this
    rfl
  simp only [change,mixed,cornerMatch v e,h]
  cases v j <;> cases v k <;> rfl

theorem witness (a : queries p⊆vs) (q : (queries p).Nodup) (m : i∈route v p)
    (r : j∈vs) (s : k∈vs) (u : i≠j) (w : i≠k) (z : j≠k) :
    ∃ f, Family vs p f ∧ (change v i j k).eval f≠0 := by
  refine ⟨mask (route v p) v (pairAt v j k),⟨?_,masked (dotEasy ..) q v⟩,
    by rw [testMask m u w z];decide⟩
  intro x y e
  have l : (∀ i∈route v p, x i=v i) ↔ ∀ i∈route v p, y i=v i := by
    have g (i) (h : i∈route v p) := e i (a (withinQueries _ _ h))
    exact ⟨fun h i n => (g i n).symm.trans (h i n),fun h i n => (g i n).trans (h i n)⟩
  simp [mask,l,pairAt,e j r,e k s]

#print axioms witness
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
