import PriceBoundary
namespace Envelope
namespace CommonList
open Histogram Occupancy.Batch
variable {Q R X : Type} {F G : Nat → X} {m i j : Nat}

def swap (F : Nat → X) (i j a : Nat) :=
  if a=i then F j else if a=j then F i else F a

def Orbit (m : Nat) (F G : Nat → X) := (outputs m F).Perm (outputs m G)

theorem exchanged (F : Nat → X) (p : Scalar.privateID m i) (q : Scalar.privateID m j)
    (u : i≠j) : Orbit m F (swap F i j) := by
  let xs := PrivateQuery.labels m
  have d : xs.Nodup := List.nodup_range'
  have x : i ∈ xs := PrivateQuery.listed.mpr p
  have y : j ∈ xs := PrivateQuery.listed.mpr q
  have v := d.mem_erase_iff.mpr ⟨Ne.symm u,y⟩
  have h : xs.Perm (i::j::Classes.delete xs i j) :=
    (List.perm_cons_erase x).trans ((List.perm_cons_erase v).cons i)
  have r : (Classes.delete xs i j).map (swap F i j)=(Classes.delete xs i j).map F := by
    apply List.map_congr_left
    intro a l
    obtain ⟨a1,a2,_⟩ := (Classes.rest d).mp l
    simp [swap,a1,a2]
  apply (h.map F).trans
  apply List.Perm.trans _ (h.map (swap F i j)).symm
  rw [List.map_cons,List.map_cons,List.map_cons,List.map_cons,r]
  simp only [swap,ite_true,ite_eq_right (Ne.symm u)]
  exact .swap _ _ _

theorem sumPerm {xs ys : List X} (p : xs.Perm ys) (f : X → Int) :
    add xs f=add ys f := by
  induction p with
  | nil => rfl
  | cons _ _ ih => simp [add,ih]
  | swap => simp only [add];omega
  | trans _ _ a b => exact a.trans b

theorem invariant [DecidableEq X] (p : Orbit m F G) (b : Nat) :
    occupancy (outputs m F) b=occupancy (outputs m G) b := by
  unfold Orbit at p
  have e : (Cache.pack id (outputs m F)).Perm (Cache.pack id (outputs m G)) := by
    apply (List.perm_ext_iff_of_nodup (nodup _) (nodup _)).mpr
    intro y
    rw [member,member,p.mem_iff]
  rw [inclusion,inclusion,sumPerm e]
  simp only [p.length_eq,p.count_eq]

#print axioms invariant
#print axioms exchanged
end CommonList
end Envelope
