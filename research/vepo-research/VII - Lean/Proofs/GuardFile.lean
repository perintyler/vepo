import GuardFree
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
namespace Guarded
open Sharp SupportGap Triples.Rewards LeafCount
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

variable {gs : List Nat}

theorem tollSupport (gs : List Nat) (es : List Edge) (h : es⊆edges gs) :
    Supported gs (toll es) := by
  intro x y a
  induction es with
  | nil => rfl
  | cons e es ih =>
    obtain ⟨i,j⟩ := e
    obtain ⟨m,u⟩ := List.cons_subset.mp h
    obtain ⟨b,c⟩ := edgeLaw.mp m
    simp only [toll,pairAt,ih u,a i b,a j c]

theorem layerSupport (s : Supported vs f) (gs : List Nat) :
    Supported (vs++gs) (layer f gs) := by
  intro x y a
  rw [layer,layer,s x y (fun i m => a i (List.mem_append_left _ m)),
    tollSupport gs _ (List.Subset.refl _) x y (fun i m => a i (List.mem_append_right _ m))]

theorem build (s : Supported vs f) (u : ∀ x, 0≤f x) (z : gs.Nodup)
    (h : gs.length=vs.length+1) (a : ∀ i∈gs, i∉vs) (m : 0∈vs++gs) :
    ∃ t ss, ss.map Site.i⊆vs++gs ∧ Guards vs f (energy t ss) := by
  let cs := clauses (vs++gs) (layer f gs)
  have e : energy (target cs.length) (file cs []) =
      wrapped (costShift (vs++gs) (layer f gs)) f gs :=
    funext (Alternating.universal (layerSupport s gs))
  exact ⟨_,_,physical _ m,e.symm ▸ guards s u z h a _⟩

theorem interval (s : Supported (List.range n) f) (u : ∀ x, 0≤f x) :
    ∃ t ss, ss.map Site.i⊆List.range (2*n+1) ∧ Guards (List.range n) f (energy t ss) := by
  obtain ⟨t,ss,a,b⟩ := build s u (gs:=List.range' n (n+1)) (List.nodup_range' 1)
    (by simp) (by simp [List.mem_range'_1];omega) (by simp [List.mem_range'_1];omega)
  refine ⟨_,_,a.trans ?_,b⟩
  intro i m
  simp only [List.mem_append,List.mem_range,List.mem_range'_1] at m ⊢
  omega

#print axioms interval
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
