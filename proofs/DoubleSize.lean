import DoublePair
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

omit [DecidableEq X] [DecidableEq C] in
theorem packedUnique (key : X → K) (xs : List X) : (Cache.pack key xs).Nodup := by
  let s : Cache.Cap X := ⟨0,0,fun _ => 0⟩
  let d : Cache.Cap K := ⟨0,0,fun _ => 0⟩
  exact (Cache.compressed (f:=key) (src:=s) (dst:=d) (fun _ => Nat.le_refl _) xs).1

omit [DecidableEq C] in
theorem floorBound (h : allowed is obs code 2 key) (d : xs.Nodup)
    (p : ∀ x∈xs, used is obs x) :
    (xs.length+1)/2≤(Cache.pack key xs).length := by
  obtain ⟨row,t,r⟩ := h.2
  have s : xs⊆(Cache.pack key xs).flatMap row := by
    intro x m
    exact List.mem_flatMap.mpr ⟨key x,Cache.mem.mpr ⟨x,m,rfl⟩,(includes t r (p x m)).1⟩
  have u (ks : List K) (b : ks⊆Cache.pack key xs) :
      (ks.flatMap row).length=ks.length*2 := by
    induction ks with
    | nil => rfl
    | cons y ys ih =>
      obtain ⟨x,m,rfl⟩ := Cache.mem.mp (b List.mem_cons_self)
      rw [List.flatMap_cons,List.length_append,(includes t r (p x m)).2,
        ih (fun _ h => b (List.mem_cons_of_mem _ h)),List.length_cons,Nat.succ_mul,Nat.add_comm]
  have l := d.length_le_of_subset s
  rw [u _ (fun _ m => m)] at l
  omega

theorem ceiling (v : C × List Nat) :
    (Cache.pack (paired is obs code) (group is obs code v)).length≤
    ((group is obs code v).length+1)/2 := by
  let us := group is obs code v
  let l := (List.range ((us.length+1)/2)).map (fun j => (v,j))
  have s : Cache.pack (paired is obs code) us⊆l := by
    intro y m
    obtain ⟨x,a,rfl⟩ := Cache.mem.mp m
    have b := List.idxOf_lt_length_iff.mpr a
    simp only [paired,(inside.mp a).2]
    exact List.mem_map.mpr ⟨us.idxOf x/2,List.mem_range.mpr (by omega),rfl⟩
  have p := (packedUnique _ _).length_le_of_subset s
  simpa [l,us] using p

#print axioms ceiling
end Double
end Combined
end Posterior
end Occupancy
