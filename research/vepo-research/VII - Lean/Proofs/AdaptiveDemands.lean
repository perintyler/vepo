import AdaptiveWitness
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

def demands (vs : List Nat) (p : Plan) : List Test :=
  (worlds vs).flatMap fun v => (route v p).flatMap fun i =>
    vs.flatMap fun j => vs.flatMap fun k =>
      if i≠j ∧ i≠k ∧ j≠k then [change v i j k] else []

theorem demandsLaw {t : Test} :
    t∈demands vs p ↔ ∃ v∈worlds vs, ∃ i∈route v p, ∃ j∈vs, ∃ k∈vs,
      i≠j ∧ i≠k ∧ j≠k ∧ t=change v i j k := by
  simp only [demands,List.mem_flatMap]
  refine exists_congr fun v => and_congr_right fun _ =>
    exists_congr fun i => and_congr_right fun _ =>
    exists_congr fun j => and_congr_right fun _ =>
    exists_congr fun k => and_congr_right fun _ => ?_
  split <;> simp_all only [List.mem_singleton,List.not_mem_nil] <;> grind

def Varies (vs : List Nat) (p : Plan) (f : Energy) :=
  ∀ v∈worlds vs, ∀ i∈route v p, ∀ j∈vs, ∀ k∈vs,
    i≠j → i≠k → j≠k → (change v i j k).eval f≠0

theorem realize (s : queries p⊆vs) (q : (queries p).Nodup) :
    ∃ f, Family vs p f ∧ Varies vs p f := by
  have h : ∀ t∈demands vs p, ∃ f, Family vs p f ∧ t.eval f≠0 := by
    intro t m
    obtain ⟨v,_,i,u,j,r,k,w,a,b,e,rfl⟩ := demandsLaw.mp m
    exact witness s q u r w a b e
  obtain ⟨f,c,a⟩ := simultaneous (Family vs p) (flatFamily vs p 0)
    (fun _ _ => familyAdd) _ h
  exact ⟨f,c,fun v m i n j r k t u w z =>
    a _ (demandsLaw.mpr ⟨v,m,i,n,j,r,k,t,u,w,z,rfl⟩)⟩

theorem sameRoute (s : queries p⊆vs) (h : ∀ i∈vs, x i=y i) :
    route x p=route y p := by
  induction p with
  | leaf => rfl
  | ask i l r a b =>
    rw [queries,List.cons_subset,List.append_subset] at s
    rw [route,route,h i s.1,a s.2.1,b s.2.2]

theorem sameResidual (s : Supported vs f) (h : ∀ i∈vs, x i=y i) :
    residual f D x=residual f D y := by
  funext z
  exact s _ _ (fun i m => by simp [force,h i m])

#print axioms realize
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
