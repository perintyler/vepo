import GuardExample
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
namespace SmallConflict
open Sharp SupportGap Triples.Rewards LeafCount Guarded
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

theorem fewer (s : Supported vs f) (i : Nat) (b : Bool) :
    Supported (vs.filter (· != i)) (fix i b f) := by
  intro x y m
  apply s
  intro j u
  by_cases e : j=i
  · simp [setAt,e]
  simp [setAt,e,m _ (by simp [u,e] : j∈vs.filter (· != i))]

theorem shorten (s : Supported vs f) (a : Valid f p) :
    Budget f (vs.length-2) (leaves p) := by
  induction p generalizing vs f with
  | leaf => exact ⟨.leaf,a,Nat.zero_le _,Nat.le_refl _⟩
  | ask i l r u w =>
    rw [leaves]
    by_cases t : vs.length≤2
    · have := nodes l
      exact ⟨.leaf,tiny s t,Nat.zero_le _,by rw [leaves];omega⟩
    by_cases m : i∈vs
    · have z : (vs.filter (· != i)).length<vs.length := by
        apply List.length_filter_lt_length_iff_exists.mpr
        exact ⟨i,m,by simp⟩
      obtain ⟨x,y,h,b⟩ := u (fewer s i false) a.1
      obtain ⟨k,v,g,e⟩ := w (fewer s i true) a.2
      exact ⟨.ask i x k,⟨y,v⟩,by rw [depth];omega,by rw [leaves];omega⟩
    have e : fix i false f=f := by
      funext x
      exact s _ _ (fun k b => by simp [setAt,show k≠i by rintro rfl;contradiction])
    have y := a.1
    rw [e] at y
    obtain ⟨q,c,d,g⟩ := u s y
    exact ⟨q,c,d,by omega⟩

#print axioms shorten
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
