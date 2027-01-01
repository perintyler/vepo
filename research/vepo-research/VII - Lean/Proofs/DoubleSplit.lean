import DoubleSize
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

open Restore
variable {D : Nat} {other : X → Z}

namespace Double
variable {z : X} {xs : List X}

open Hall.Seed
variable [DecidableEq C]

theorem splitKeys (p : allowed is obs code 2 key) :
    (Cache.pack key (cells is obs)).length=
    ((Cache.pack (signature is obs code) (cells is obs)).map
      (fun v => (Cache.pack key (group is obs code v)).length)).sum := by
  rw [← List.length_flatMap (f:=fun v => Cache.pack key (group is obs code v))]
  apply List.Perm.length_eq
  apply (List.perm_ext_iff_of_nodup (packedUnique _ _) ?_).mpr
  · intro y
    constructor
    · intro m
      obtain ⟨x,a,rfl⟩ := Cache.mem.mp m
      exact List.mem_flatMap.mpr ⟨_,Cache.mem.mpr ⟨x,a,rfl⟩,
        Cache.mem.mpr ⟨x,inside.mpr ⟨existsCell.mp a,rfl⟩,rfl⟩⟩
    intro m
    obtain ⟨_,_,h⟩ := List.mem_flatMap.mp m
    obtain ⟨x,a,rfl⟩ := Cache.mem.mp h
    exact Cache.mem.mpr ⟨x,existsCell.mpr (inside.mp a).1,rfl⟩
  apply List.pairwise_flatMap.mpr
  refine ⟨fun _ _ => packedUnique _ _,List.Pairwise.imp ?_ (packedUnique _ _)⟩
  intro u v h x a y b e
  obtain ⟨r,t,rfl⟩ := Cache.mem.mp a
  obtain ⟨l,z,rfl⟩ := Cache.mem.mp b
  obtain ⟨m,n⟩ := inside.mp t
  obtain ⟨i,j⟩ := inside.mp z
  exact h (n.symm.trans ((equal p _ m _ i e).trans j))

def optimum (is : List I) (obs : I → List X) (code : X → C) :=
  (collect ((cells is obs).map (signature is obs code))).map
    (fun v => ((group is obs code v).length+1)/2) |>.sum

#print axioms splitKeys
end Double
end Combined
end Posterior
end Occupancy
