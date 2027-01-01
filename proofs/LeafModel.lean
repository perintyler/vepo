import LeafFresh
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

theorem localWitness (a : queries p⊆vs) (q : Fresh p) (m : i∈route v p)
    (r : j∈vs) (s : k∈vs) (u : i≠j) (w : i≠k) (z : j≠k) :
    ∃ f, Family vs p f ∧ (change v i j k).eval f≠0 := by
  refine ⟨mask (route v p) v (pairAt v j k),⟨?_,localMask (dotEasy ..) q v⟩,
    by rw [testMask m u w z];decide⟩
  intro x y e
  have l : (∀ i∈route v p, x i=v i) ↔ ∀ i∈route v p, y i=v i := by
    have g (i) (h : i∈route v p) := e i (a (withinQueries _ _ h))
    exact ⟨fun h i n => (g i n).symm.trans (h i n),fun h i n => (g i n).trans (h i n)⟩
  simp [mask,l,pairAt,e j r,e k s]

theorem realizeFresh (s : queries p⊆vs) (q : Fresh p) :
    ∃ f, Family vs p f ∧ Varies vs p f := by
  have h : ∀ t∈demands vs p, ∃ f, Family vs p f ∧ t.eval f≠0 := by
    intro t m
    obtain ⟨v,_,i,u,j,r,k,w,a,b,e,rfl⟩ := demandsLaw.mp m
    exact localWitness s q u r w a b e
  obtain ⟨f,c,a⟩ := simultaneous (Family vs p) (flatFamily vs p 0)
    (fun _ _ => familyAdd) _ h
  exact ⟨f,c,fun v m i n j r k t u w z =>
    a _ (demandsLaw.mpr ⟨v,m,i,n,j,r,k,t,u,w,z,rfl⟩)⟩

theorem model (s : queries p⊆vs) (a : Fresh p) (m : 0∈vs) :
    ∃ t ss, ss.map Site.i⊆vs ∧ Family vs p (energy t ss) ∧ Varies vs p (energy t ss) := by
  obtain ⟨f,u,h⟩ := realizeFresh s a
  let cs := clauses vs f
  have e : energy (target cs.length) (file cs []) =
      (fun x => costShift vs f+2*f x) := funext (Alternating.universal u.1)
  exact ⟨_,_,physical f m,e.symm ▸ shift u h (costShift vs f)⟩

#print axioms model
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
