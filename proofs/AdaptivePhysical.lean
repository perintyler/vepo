import AdaptiveFew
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

def Uses (vs : List Nat) (cs : Formula) := ∀ l∈cs.flatten, l.1∈vs

theorem usesGate {cs : Formula} {b : Bool} (h : Uses vs cs) :
    Uses (i::vs) (Alternating.gate (i,b) cs) := by
  intro l m
  obtain ⟨c,q,w⟩ := List.mem_flatten.mp m
  obtain ⟨d,r,rfl⟩ := List.mem_map.mp q
  rcases List.mem_cons.mp w with rfl|u
  · exact List.mem_cons_self
  exact List.mem_cons_of_mem _ (h _ (List.mem_flatten.mpr ⟨d,r,u⟩))

theorem usesEncode (vs : List Nat) (g : Bits → Nat) : Uses vs (encode vs g) := by
  induction vs generalizing g with
  | nil =>
    intro l m
    obtain ⟨c,q,w⟩ := List.mem_flatten.mp m
    simp [Alternating.encode] at q
    grind
  | cons i vs ih =>
    intro l m
    rw [Alternating.encode,List.flatten_append,List.mem_append] at m
    rcases m with u|u <;> exact usesGate (ih _) l u

theorem usesBoard (cs : Formula) (ls : Clause) (m : 0∈vs)
    (h : Uses vs cs) (u : ∀ l∈ls, l.1∈vs) : (board ls cs).map Site.i ⊆ vs := by
  induction cs with
  | nil =>
    intro i p
    obtain ⟨d,e,rfl⟩ := List.mem_map.mp p
    obtain ⟨l,b,rfl⟩ := List.mem_map.mp e
    exact u l b
  | cons c cs ih =>
    rw [board,List.map_append,List.append_subset,List.map_cons,List.cons_subset]
    refine ⟨?_,m,ih (fun l e => h l (by simp [e]))⟩
    intro i p
    obtain ⟨d,e,rfl⟩ := List.mem_map.mp p
    obtain ⟨l,b,rfl⟩ := List.mem_map.mp e
    exact h l (by simp [b])

theorem physical (f : Energy) (m : 0∈vs) :
    (file (clauses vs f) []).map Site.i ⊆ vs := by
  have u : Uses vs (clauses vs f) := usesEncode _ _
  refine usesBoard _ _ m u ?_
  intro l b
  rw [List.append_nil] at b
  obtain ⟨d,h,rfl⟩ := List.mem_map.mp b
  exact u d h

#print axioms physical
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
