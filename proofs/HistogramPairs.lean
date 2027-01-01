import ClassOptimum
namespace Envelope
namespace Histogram
open Classes FixedLoss
variable {α : Type} [DecidableEq α] {F : Nat → α} {xs : Word} {ys : List α}
  {i j n : Nat}

def unique : List α → List α
  | [] => []
  | x::zs => if x ∈ zs then unique zs else x::unique zs

theorem keys {x : α} : x ∈ unique ys ↔ x ∈ ys := by
  induction ys with
  | nil => simp [unique]
  | cons y ys ih => rw [unique];split <;> simp only [List.mem_cons,ih] <;> grind

theorem once (ys : List α) : (unique ys).Nodup := by
  induction ys with
  | nil => simp [unique]
  | cons y ys ih => rw [unique];split <;> simp_all [keys]

def pairs (zs ys : List α) := (ys.map (fun y => zs.count y / 2)).sum

theorem insert (ys zs : List α) (y : α) (d : ys.Nodup) :
    pairs (y::y::zs) ys = pairs zs ys + if y ∈ ys then 1 else 0 := by
  induction ys with
  | nil => simp [pairs]
  | cons a ys ih =>
    obtain ⟨u,v⟩ := List.nodup_cons.mp d
    specialize ih v
    unfold pairs at *
    by_cases h : y=a
    · subst y
      simp only [List.map_cons,List.sum_cons,List.count_cons_self,List.mem_cons,
        true_or,ite_true,ite_eq_right u] at *
      omega
    simp only [List.map_cons,List.sum_cons,List.count_cons_of_ne h,List.mem_cons,
      h,false_or]
    omega

theorem remove (d : xs.Nodup) (p : i ∈ xs) (q : j ∈ xs) (u : i≠j)
    (e : F i=F j) (a : ys.Nodup) (b : xs.map F ⊆ ys) :
    pairs (xs.map F) ys = pairs ((delete xs i j).map F) ys + 1 := by
  have v := d.mem_erase_iff.mpr ⟨Ne.symm u,q⟩
  have perm := ((List.perm_cons_erase p).trans
    ((List.perm_cons_erase v).cons i)).map F
  simp only [List.map_cons,e] at perm
  have g : F j ∈ ys := b (List.mem_map_of_mem q)
  rw [show pairs (xs.map F) ys = pairs (F j::F j::(delete xs i j).map F) ys by
        unfold pairs; simp only [perm.count_eq,delete],
      insert _ _ _ a,ite_eq_left g]

#print axioms remove
end Histogram
end Envelope
