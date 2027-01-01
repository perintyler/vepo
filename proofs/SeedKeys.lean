import HallLaw
import PairPermutation
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

noncomputable def keys (is : List I) (obs : I → List X) := Cache.pack id (is.flatMap obs)

theorem unique (is : List I) (obs : I → List X) : (keys is obs).Nodup := by
  let c : Cache.Cap X := ⟨0,0,fun _ => 0⟩
  exact (Cache.compressed (src:=c) (dst:=c) (f:=id) (fun _ => Nat.le_refl _)
    (is.flatMap obs)).1

theorem covers (m : i∈is) (obs : I → List X) : obs i⊆keys is obs := by
  intro x t
  exact Cache.mem.mpr ⟨x,List.mem_flatMap.mpr ⟨i,m,t⟩,rfl⟩

theorem restrict (d : (obs i).Nodup) (m : i∈is) (f : X → Int) :
    add (obs i) f=add (keys is obs) (fun x => if x∈obs i then f x else 0) := by
  let p := fun x => decide (x∈obs i)
  have e : (obs i).Perm ((keys is obs).filter p) := by
    apply (List.perm_ext_iff_of_nodup d (List.Pairwise.filter p (unique is obs))).mpr
    intro x
    simp only [List.mem_filter,p,decide_eq_true_eq]
    exact ⟨fun h => ⟨covers m obs h,h⟩,And.right⟩
  rw [Stop.Sharp.permAdd e]
  generalize keys is obs=ys
  induction ys with
  | nil => rfl
  | cons x ys ih => by_cases h : x∈obs i <;> simp [p,h,add] at ih ⊢ <;> rw [ih]

def tickets (xs : List X) (g : Nat) :=
  xs.flatMap (fun x => (List.range g).map (fun z => (x,z)))

theorem ticketUnique (p : xs.Nodup) (g : Nat) : (tickets xs g).Nodup := by
  apply List.pairwise_flatMap.mpr
  constructor
  · intro x _
    apply List.pairwise_map.mpr
    exact (List.nodup_range (n:=g)).imp (fun h u => h (congrArg Prod.snd u))
  apply List.Pairwise.imp _ p
  intro x y h a m b k
  obtain ⟨z,_,rfl⟩ := List.mem_map.mp m
  obtain ⟨w,_,rfl⟩ := List.mem_map.mp k
  exact fun u => h (congrArg Prod.fst u)

theorem total (xs : List X) (g : Nat) (f : X × Nat → Int) :
    add (tickets xs g) f=add xs (fun x => add (List.range g) (fun z => f (x,z))) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [tickets,List.flatMap_cons,appendSum,Transition.mapAdd,add]
    exact congrArg (_+·) ih

#print axioms restrict
#print axioms ticketUnique
end Seed
end Hall
end Occupancy
