import AdaptiveClauses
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

namespace Sharp
variable {g : Energy} {k j' : Nat} {p : Plan} {c : Int}

theorem width (p : Plan) (k : Nat) :
    ∀ c∈script p k, c.length≤depth p+2 := by
  induction p generalizing k with
  | leaf => simp [script]
  | ask i l r a b =>
    intro c m
    rw [script,List.mem_cons,List.mem_append] at m
    rw [depth]
    rcases m with rfl|m|m
    · simp [triple]
    · obtain ⟨d,h,rfl⟩ := List.mem_map.mp m
      have := a _ _ h
      rw [List.length_cons]
      omega
    obtain ⟨d,h,rfl⟩ := List.mem_map.mp m
    have := b _ _ h
    rw [List.length_cons]
    omega

theorem volume (cs : Formula) (n : Nat) (h : ∀ c∈cs, c.length≤n) :
    cs.flatten.length≤cs.length*n := by
  induction cs with
  | nil => simp
  | cons c cs ih =>
    have := ih (fun _ m => h _ (List.mem_cons_of_mem _ m))
    have := h c (by simp)
    rw [List.flatten_cons,List.length_append,List.length_cons,Nat.succ_mul]
    omega

theorem small (p : Plan) (k : Nat) (x : Bits) :
    let cs := script p k
    (target cs.length).length=2*size p ∧
    (render (file cs []) x).length≤size p*(depth p+3) := by
  dsimp only
  have a := volume _ _ (width p k)
  rw [countScript] at a
  rw [targetLength,Alternating.fixed,countScript,show count x []=0 by rfl,
    show size p*(depth p+3)=size p*(depth p+2)+size p from Nat.mul_succ ..]
  omega

theorem smallSpectrum (d n : Nat) (a : d≤n) (b : n<2^d) :
    ∃ t ss, Exact (energy t ss) d n ∧ t.length=2*n ∧
      ∀ x, (render ss x).length≤n*(d+3) := by
  obtain ⟨p,rfl,rfl⟩ := shape d n a b
  exact ⟨_,_,compact p 0,(small p 0 base).1,fun x => (small p 0 x).2⟩

#print axioms smallSpectrum
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
