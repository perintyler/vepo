import AdaptiveTight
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

theorem follow (a : i∉queries p) (b : Bool) (x : Bits) :
    route (setAt x i b) p=route x p := by
  apply sameRoute (List.Subset.refl _)
  intro j m
  simp [setAt,show j≠i by rintro rfl;contradiction]

theorem cleanFork {l r : Plan} (a : (queries (.ask i l r)).Nodup) :
    i∉queries l ∧ i∉queries r ∧ (queries l).Nodup ∧ (queries r).Nodup := by
  simp only [queries,List.nodup_cons,List.mem_append,not_or,List.nodup_append] at a
  exact ⟨a.1.1,a.1.2,a.2.1,a.2.2.1⟩

theorem reaches (a : (queries p).Nodup) (m : j∈queries p) :
    ∃ x, j∈route x p := by
  induction p with
  | leaf => simp [queries] at m
  | ask i l r u w =>
    obtain ⟨c,d,e,g⟩ := cleanFork a
    rw [queries,List.mem_cons,List.mem_append] at m
    rcases m with rfl|m|m
    · exact ⟨base,by simp [route]⟩
    · obtain ⟨x,h⟩ := u e m
      exact ⟨setAt x i false,by simp [route,setAt,follow c,h]⟩
    obtain ⟨x,h⟩ := w g m
    exact ⟨setAt x i true,by simp [route,setAt,follow d,h]⟩

theorem longPath (a : (queries p).Nodup) : ∃ x,
    (route x p).Nodup ∧ (route x p).length=depth p := by
  induction p with
  | leaf => exact ⟨base,by simp [route],rfl⟩
  | ask i l r u w =>
    obtain ⟨c,d,e,g⟩ := cleanFork a
    by_cases q : depth r≤depth l
    · obtain ⟨x,m,h⟩ := u e
      have z : i∉route x l := fun h => c (withinQueries l x h)
      exact ⟨setAt x i false,by simp [route,setAt,follow c,z,m,h,depth,Nat.max_eq_left q]⟩
    obtain ⟨x,m,h⟩ := w g
    have z : i∉route x r := fun h => d (withinQueries r x h)
    exact ⟨setAt x i true,by simp [route,setAt,follow d,z,m,h,depth,
      Nat.max_eq_right (show depth l≤depth r by omega)]⟩

theorem fixedLaw (s : queries p⊆vs) (a : Family vs p f) (u : Varies vs p f)
    (q : (queries p).Nodup) :
    All f D ↔ Few vs D ∨ queries p⊆D := by
  constructor
  · intro h
    by_cases m : Few vs D
    · exact .inl m
    refine .inr (fun j b => ?_)
    obtain ⟨x,e⟩ := reaches q b
    exact tightRoute s a u (h x).1 m e
  rintro (e|e)
  · exact fewWorks a.1 e
  exact exhaustion (valid a.2) ((allowedLaw _).mpr e)

#print axioms fixedLaw
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
