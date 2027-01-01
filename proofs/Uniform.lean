import Realize
namespace Groups
namespace Footprints
open Shared Receipts Receipts.Policy
variable {G X : Type}

def family (groups : List G) (items : List X) : Family (G × X) :=
  fun f => ∃ g ∈ groups, ∃ i ∈ items, f=lossAt g i

theorem matrix {groups : List G} {items : List X} (a : groups.Nodup) (b : items.Nodup) :
    Shape (List.replicate groups.length items.length) (family groups items) := by
  induction groups with
  | nil =>
    rw [show family ([] : List G) items = fun _ => False by funext; simp [family]]
    exact .nil
  | cons g gs ih =>
    obtain ⟨z,r⟩ := List.nodup_cons.mp a
    have e : family (g::gs) items = plus g items (family gs items) := by
      funext f
      apply propext
      simp only [family,plus,List.mem_cons]
      grind
    rw [e,List.length_cons,List.replicate_succ]
    refine .cons g _ b ?_ (ih r)
    rintro _ ⟨i,m,x,_,rfl⟩ y p
    exact z ((show g=i from p.1).symm ▸ m)

theorem exactCost {groups : List G} {items : List X} (a : groups.Nodup) (b : items.Nodup)
    (two : ∀ x : X, ∃ y, y ≠ x) (m : 1 < groups.length * items.length) (t : Nat) :
    (∃ tree : Tree (G × X) (t+1), Exact (withNone (family groups items)) id tree) ↔
      Pack t items.length groups.length 0 := by
  have z := acquire two (matrix a b) (by rwa [repSum]) t
  simpa [Pack,block] using z

theorem fourEight {groups : List G} {items : List X}
    (a : groups.Nodup) (b : items.Nodup) (two : ∀ x : X, ∃ y, y ≠ x)
    (g : groups.length=8) (k : items.length=4) :
    (∃ tree : Tree (G × X) 6, Exact (withNone (family groups items)) id tree) ∧
    ¬ (∃ tree : Tree (G × X) 5, Exact (withNone (family groups items)) id tree) := by
  have e := exactCost a b two (by rw [g,k]; decide)
  rw [e 5,e 4,k,g]
  exact ⟨five.1,fun h => (by decide : ¬ 8 ≤ u 4 3) (uniform h)⟩

#print axioms exactCost
#print axioms fourEight
end Footprints
end Groups

