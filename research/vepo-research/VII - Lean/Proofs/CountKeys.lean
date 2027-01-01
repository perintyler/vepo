import Draws
namespace Occupancy
namespace Batch
variable {X Y : Type} {n k b : Nat}



theorem nodup (xs : List X) : (Cache.pack id xs).Nodup := by
  induction xs with
  | nil => simp [Cache.pack]
  | cons x xs ih =>
    rw [Cache.pack]
    dsimp only
    split
    · exact ih
    · exact List.nodup_cons.mpr ⟨by assumption,ih⟩

theorem member (xs : List X) (x : X) : x∈Cache.pack id xs ↔ x∈xs := by
  simp [Cache.mem]

theorem occurs {xs ys : List X} (h : ys∈draws xs b) : ys⊆xs := by
  induction b generalizing ys with
  | zero =>
    have : ys=[] := by simpa [draws] using h
    simp [this]
  | succ b ih =>
    obtain ⟨x,e,l⟩ := List.mem_flatMap.mp h
    obtain ⟨zs,m,rfl⟩ := List.mem_map.mp l
    exact List.cons_subset.mpr ⟨e,ih m⟩

variable [DecidableEq X]
theorem packSize (xs ys : List X) (d : ys⊆xs) :
    ((Cache.pack id ys).length:Int)=
    add (Cache.pack id xs) (fun a => 1-miss a ys) := by
  let p (x : X) := decide (x∈ys)
  have e : (Cache.pack id ys).Perm ((Cache.pack id xs).filter p) := by
    apply (List.perm_ext_iff_of_nodup (nodup ys) ((nodup xs).filter _)).mpr
    intro x
    simp only [List.mem_filter,p,member,decide_eq_true_eq]
    exact ⟨fun h => ⟨d h,h⟩,And.right⟩
  rw [e.length_eq]
  generalize Cache.pack id xs=ks
  induction ks with
  | nil => simp [add]
  | cons a ks ih =>
    rw [List.filter_cons,add]
    by_cases v : a∈ys <;> simp [p,v,miss] at ih ⊢ <;> omega

noncomputable def occupancy (xs : List X) (b : Nat) :=
  add (draws xs b) (fun ys => (Cache.pack id ys).length)

theorem inclusion (xs : List X) (b : Nat) :
    occupancy xs b=add (Cache.pack id xs)
      (fun a => (xs.length:Int)^b-((xs.length:Int)-xs.count a)^b) := by
  unfold occupancy
  rw [addExt (g:=fun ys => add (Cache.pack id xs) (fun a => 1-miss a ys))
    (fun ys m => packSize _ _ (occurs m))]
  rw [exchange (draws xs b) (Cache.pack id xs) (fun ys a => 1-miss a ys)]
  apply addExt
  intro a _
  rw [addSub,population,absent]
#print axioms inclusion
end Batch
end Occupancy
