import LeafModel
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
namespace LeafCount
open Sharp SupportGap Triples.Rewards
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

theorem parts {l r : Plan} (a : Fresh (.ask i l r)) :
    i∉queries l ∧ i∉queries r ∧ Fresh l ∧ Fresh r :=
  ⟨fun m => a.1 (List.mem_append_left _ m),fun m => a.1 (List.mem_append_right _ m),a.2⟩

theorem hasRoute (a : Fresh p) (m : j∈queries p) :
    ∃ x, j∈route x p := by
  induction p with
  | leaf => simp [queries] at m
  | ask i l r u w =>
    obtain ⟨c,d,e,g⟩ := parts a
    rw [queries,List.mem_cons,List.mem_append] at m
    rcases m with rfl|m|m
    · exact ⟨base,by simp [route]⟩
    · obtain ⟨x,h⟩ := u e m
      exact ⟨setAt x i false,by simp [route,setAt,follow c,h]⟩
    obtain ⟨x,h⟩ := w g m
    exact ⟨setAt x i true,by simp [route,setAt,follow d,h]⟩

theorem deepRoute (a : Fresh p) : ∃ x,
    (route x p).Nodup ∧ (route x p).length=depth p := by
  induction p with
  | leaf => exact ⟨base,by simp [route],rfl⟩
  | ask i l r u w =>
    obtain ⟨c,d,e,g⟩ := parts a
    by_cases q : depth r≤depth l
    · obtain ⟨x,m,h⟩ := u e
      have z : i∉route x l := fun h => c (withinQueries l x h)
      exact ⟨setAt x i false,by simp [route,setAt,follow c,z,m,h,depth,Nat.max_eq_left q]⟩
    obtain ⟨x,m,h⟩ := w g
    have z : i∉route x r := fun h => d (withinQueries r x h)
    exact ⟨setAt x i true,by simp [route,setAt,follow d,z,m,h,depth,
      Nat.max_eq_right (show depth l≤depth r by omega)]⟩

theorem fixedRule (s : queries p⊆vs) (a : Family vs p f) (u : Varies vs p f)
    (q : Fresh p) :
    All f D ↔ Few vs D ∨ queries p⊆D := by
  constructor
  · intro h
    by_cases m : Few vs D
    · exact .inl m
    refine .inr (fun j b => ?_)
    obtain ⟨x,e⟩ := hasRoute q b
    exact tightRoute s a u (h x).1 m e
  rintro (e|e)
  · exact fewWorks a.1 e
  exact exhaustion (valid a.2) ((allowedLaw _).mpr e)

#print axioms fixedRule
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
