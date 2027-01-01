import AdaptiveLeast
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

variable {us : List Nat} {p : Plan}

theorem closed (h : Ready f) (D : SetList) (v : Bits) :
    Ready (residual f D v) := by
  obtain ⟨⟨fs,rfl⟩,q⟩ := h
  exact ⟨⟨_,restrictLaw fs D v⟩,(pinLaw ..).mpr ((balance _).mp
    ⟨_,fun i j b m => coloring ((CutModel.switchLaw fs).mp q) i j b m.2.2⟩)⟩

theorem enlarge (e : D⊆us) (h : Ready (residual f D v)) :
    Ready (residual f us v) := by
  have a : residual (residual f D v) us v=residual f us v := by
    funext x
    have u : force D v (force us v x)=force us v x := by
      funext k
      by_cases p : k∈D
      · simp [force,p,e p]
      simp [force,p]
    simp only [residual,u]
  rw [← a]
  exact closed h _ _

def route (v : Bits) : Plan → SetList
  | .leaf => []
  | .ask i l h => i::(if v i then route v h else route v l)

theorem routeLaw (h : Valid f p) (m : allowed us p) (v : Bits) :
    route v p⊆us ∧ (route v p).length≤depth p ∧ Ready (residual f (route v p) v) := by
  induction p generalizing f with
  | leaf =>
    exact ⟨List.nil_subset _,Nat.le_refl _,closed h _ _⟩
  | ask i l r a b =>
    have q (D : SetList) :
        residual (fix i (v i) f) D v=residual f (i::D) v := by rw [afterPin,setSelf]
    cases e : v i
    · obtain ⟨y,z,g⟩ := a h.1 m.2.1
      rw [e] at q
      rw [q] at g
      simp only [route,e,Bool.false_eq_true,ite_false,depth,List.length_cons]
      exact ⟨List.cons_subset.mpr ⟨m.1,y⟩,by omega,g⟩
    obtain ⟨y,z,g⟩ := b h.2 m.2.2
    rw [e] at q
    rw [q] at g
    simp only [route,e,ite_true,depth,List.length_cons]
    exact ⟨List.cons_subset.mpr ⟨m.1,y⟩,by omega,g⟩

theorem exhaustion (h : Valid f p) (m : allowed us p) : All f us := by
  intro v
  obtain ⟨s,_,q⟩ := routeLaw h m v
  exact enlarge s q

theorem criterion :
    (leastPlan t ss us).isSome=true ↔ All (energy t ss) us := by
  refine ⟨fun h => ?_,leastExists⟩
  obtain ⟨p,q⟩ := Option.isSome_iff_exists.mp h
  exact exhaustion (leastLaw q).2.1 (leastLaw q).1

#print axioms criterion
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
