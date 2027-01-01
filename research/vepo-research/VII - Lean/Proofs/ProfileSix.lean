import ProfileMultiply
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Rect
open Linear
variable {Y : Type} {vs ws : List (Mask Y)} {bs : List (Mask X × Mask Y)}

namespace Six

abbrev S := Fin 6
abbrev exceptAt (i : S) : Mask S := fun x => x≠i
def tests := truth S::(List.finRange 6).map exceptAt
def tiny := ([0,1,2,3,4] : List S).map exceptAt

theorem valid (i : S) : exceptAt i∈tests :=
  List.mem_cons_of_mem _ (List.mem_map.mpr ⟨_,List.mem_finRange i,rfl⟩)

theorem unique {x y : S} (p : same (allOf tests) x y) : x=y :=
  Classical.byContradiction fun d => (p _ (valid x)).mpr (Ne.symm d) rfl

theorem inj {i j : S} (e : exceptAt i=exceptAt j) : i=j := by
  apply Classical.byContradiction
  intro d
  have b : exceptAt j i := d
  exact (show exceptAt i i from e.symm ▸ b) rfl

theorem six : ((List.finRange 6).map exceptAt).Nodup := by
  have k (xs : List S) (a : xs.Nodup) : (xs.map exceptAt).Nodup := by
    induction xs with
    | nil => simp
    | cons x xs ih =>
      obtain ⟨n,h⟩ := List.nodup_cons.mp a
      rw [List.map_cons,List.nodup_cons]
      refine ⟨?_,ih h⟩
      intro m
      obtain ⟨y,b,e⟩ := List.mem_map.mp m
      exact n (inj e ▸ b)
  exact k _ (List.nodup_finRange _)

theorem five (bs : List (Mask S)) (s : bs⊆tests) (k : identifies tests (allOf bs)) :
    5≤bs.length := by
  by_cases a : ∃ i, exceptAt i∉bs
  · obtain ⟨i,n⟩ := a
    have sub : (List.finRange 6).map exceptAt ⊆ exceptAt i::bs := by
      intro t m
      obtain ⟨j,_,rfl⟩ := List.mem_map.mp m
      apply List.mem_cons.mpr
      by_cases b : exceptAt j∈bs
      · exact Or.inr b
      left
      apply congrArg exceptAt
      apply unique
      apply k
      intro u v
      rcases List.mem_cons.mp (s v) with rfl|m
      · exact Iff.rfl
      obtain ⟨l,_,rfl⟩ := List.mem_map.mp m
      have y : j≠l := by rintro rfl;exact b v
      have z : i≠l := by rintro rfl;exact n v
      exact iff_of_true y z
    have := six.length_le_of_subset sub
    simp at this;omega
  have sub : (List.finRange 6).map exceptAt ⊆ bs := by
    intro t m
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp m
    exact Classical.byContradiction fun r => a ⟨j,r⟩
  have := six.length_le_of_subset sub
  simp at this;omega

theorem attained : tiny⊆tests ∧ identifies tests (allOf tiny) ∧ tiny.length=5 := by
  refine ⟨?_,?_,rfl⟩
  · intro t m
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp m
    exact valid _
  intro x y r
  have e : x=y := by
    have h : ∀ i∈([0,1,2,3,4] : List S), x≠i ↔ y≠i :=
      fun _ b => r _ (List.mem_map.mpr ⟨_,b,rfl⟩)
    have law : ∀ x y : S, (∀ i∈([0,1,2,3,4] : List S), x≠i ↔ y≠i) → x=y := by decide
    exact law x y h
  subst y
  exact fun _ _ => Iff.rfl

#print axioms five
end Six
end Rect
end Profiles
end Shared
