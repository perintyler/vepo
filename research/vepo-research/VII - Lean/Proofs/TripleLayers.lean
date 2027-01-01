import TripleContext
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

def layers (t : Word) (ss : List Site) (D : SetList) :=
  (worlds D).map (fun v => generated t (frozen ss D v))

theorem layerCount (t : Word) (ss : List Site) (D : SetList) :
    (layers t ss D).length=2^D.length := by rw [layers,List.length_map,population]

def passes (ls : List (List File)) (A : SetList) :=
  ls.all fun fs => (prepare (restrict fs A base)).isSome

theorem layerLaw (q : Quadratic (energy t ss) D) (v : Bits) :
    price (generated t (frozen ss D v))=residual (energy t ss) D v := by
  rw [← energyLaw]
  exact sameCost (testLaw.mpr (by rw [energyLaw];exact q v))

theorem passesLaw {ls : List (List File)} :
    passes ls A=true ↔ ∀ fs∈ls, Balanced (delete (signs fs) A) := by
  simp only [passes,List.all_eq_true,Option.isSome_iff_ne_none,ne_eq,reject,
    Classical.not_not,restrictLaw,pinLaw]

theorem layered (q : Quadratic (energy t ss) D) (s : D⊆A) :
    passes (layers t ss D) A=true ↔ All (energy t ss) A := by
  rw [passesLaw]
  simp only [layers,List.forall_mem_map]
  constructor
  · intro h v
    obtain ⟨w,m,e⟩ := coversPins D v
    let fs := generated t (frozen ss D w)
    have u : residual (price fs) A v=residual (energy t ss) A v := by
      rw [show price fs=_ from layerLaw q w]
      funext x
      unfold residual
      apply congrArg (energy t ss)
      funext i
      by_cases b : i∈D
      · simp [force,b,s b,e i b]
      simp [force,b]
    rw [← u]
    exact ⟨⟨_,restrictLaw ..⟩,(pinLaw ..).mpr (h w m)⟩
  intro h v _
  apply (pinLaw _ _ v).mp
  rw [layerLaw q v]
  have g : residual (residual (energy t ss) D v) A v=residual (energy t ss) A v := by
    funext x
    unfold residual
    apply congrArg (energy t ss)
    funext i
    by_cases b : i∈D
    · simp [force,b,s b]
    simp [force,b]
  rw [g]
  exact (h v).2

#print axioms layered
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
