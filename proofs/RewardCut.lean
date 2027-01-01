import RewardNetwork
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

namespace Rewards
open Adaptive
variable {ls : SetList} {c : Int}

def net (es : Graph) : Net := ⟨bias (layout es),network es 0⟩

theorem represented (es : Graph) :
    Models (energy (goal es) (sites es)) (net es) := by
  rw [transfer]
  intro x
  refine ⟨⟨select x es 0,?_⟩,fun h => ?_⟩
  · rw [CutModel.value,net]
    dsimp only
    rw [(networkLaw _ _ _ _).2 (fun _ _ => rfl)]
  exact Int.add_le_add_left (networkLaw x h es 0).1 _

theorem arcCount (es : Graph) (i : Nat) :
    (network es i).length=es.length+es.flatten.length := by
  induction es generalizing i with
  | nil => rfl
  | cons e es ih =>
    simp only [network,List.length_append,ih,star,spokes,List.length_cons,
      List.length_map,List.flatten_cons]
    omega

theorem auxRange (es : Graph) (i : Nat) (a : Arc) (m : a∈network es i)
    (h : a.a=Pin.aux k ∨ a.b=Pin.aux k) : i≤k ∧ k<i+es.length := by
  induction es generalizing i with
  | nil => simp [network] at m
  | cons e es ih =>
    rw [network,List.mem_append] at m
    rw [List.length_cons]
    rcases m with b|b
    · rw [star,List.mem_cons] at b
      rcases b with rfl|b
      · simp at h;omega
      obtain ⟨j,_,rfl⟩ := List.mem_map.mp b
      simp at h;omega
    have := ih _ b;omega

theorem separation (h : Uniform es) :
    Cuts (energy (goal es) (sites es)) ∧
    (Adaptive.Within (energy (goal es) (sites es)) us n ↔
      ∃ D, D⊆us ∧ D.Nodup ∧ D.length≤n ∧ Covers es D) :=
  ⟨⟨_,represented es⟩,reduction h⟩

#print axioms separation
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
