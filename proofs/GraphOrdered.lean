import GraphPicks
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

abbrev Inc (xs : List Nat) := xs.Pairwise (·<·)

theorem orderedSub (a : Inc xs) (b : Inc ys) (s : xs⊆ys) : xs.Sublist ys := by
  induction ys generalizing xs with
  | nil => simp at s;subst xs;exact List.nil_sublist _
  | cons y ys ih =>
    obtain ⟨l,r⟩ := List.pairwise_cons.mp b
    by_cases m : y∈xs
    · cases xs with
      | nil => contradiction
      | cons x xs =>
        obtain ⟨t,u⟩ := List.pairwise_cons.mp a
        have e : x=y := by
          rcases List.mem_cons.mp (s List.mem_cons_self) with e|e
          · exact e
          have h := l _ e
          rcases List.mem_cons.mp m with e|e
          · exact e.symm
          have := t _ e;omega
        subst x
        apply List.Sublist.cons_cons
        apply ih u r
        intro z j
        have := t z j
        exact (List.mem_cons.mp (s (List.mem_cons_of_mem _ j))).resolve_left (by omega)
    apply List.Sublist.cons
    exact ih a r (fun z j => (List.mem_cons.mp (s j)).resolve_left (by rintro rfl;contradiction))

theorem increasing : Inc (shifts q) :=
  List.pairwise_map.mpr (List.Pairwise.imp (fun {_ _} h => Nat.succ_lt_succ h) List.pairwise_lt_range)

theorem orderedPick (b : Inc ys) :
    xs∈picks n ys ↔ xs.length=n ∧ Inc xs ∧ xs⊆ys := by
  rw [pickLaw]
  exact ⟨fun ⟨h,t⟩ => ⟨h,b.sublist t,t.subset⟩,
    fun ⟨h,t,u⟩ => ⟨h,orderedSub t b u⟩⟩

theorem interior : xs∈picks n (shifts q) ↔
    xs.length=n ∧ Inc xs ∧ ∀ x∈xs, 0<x ∧ x<q := by
  rw [orderedPick increasing]
  simp only [List.subset_def,shiftLaw]

theorem vertices : xs∈picks n (List.range m) ↔
    xs.length=n ∧ Inc xs ∧ ∀ x∈xs, x<m := by
  rw [orderedPick List.pairwise_lt_range]
  simp only [List.subset_def,List.mem_range]

#print axioms interior
end Graph
end Layers
end EndTrim
