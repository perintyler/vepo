import ProbeBank
namespace Envelope
namespace FixedProbe

theorem distinct (B K : Nat) {labels : Word} (nd : labels.Nodup) :
    (names B K labels).Nodup := by
  have ports (b : Bool) : (labels.map (port B K b)).Nodup := by
    apply List.Pairwise.map _ _ nd
    intro x y ne eq
    unfold port at eq
    omega
  have trunk : ((List.range (K+1)).map (B+·)).Nodup := by
    apply List.Pairwise.map _ _ List.nodup_range
    intro x y ne eq
    omega
  have disjoint (b : Bool) : ∀ x ∈ ((List.range (K+1)).map (B+·)),
      ∀ y ∈ labels.map (port B K b), x ≠ y := by
    rintro x u _ v rfl
    obtain ⟨i,l,rfl⟩ := List.mem_map.mp u
    obtain ⟨y,_,e⟩ := List.mem_map.mp v
    have := List.mem_range.mp l
    unfold port at e
    omega
  apply List.nodup_append.mpr
  refine ⟨List.nodup_append.mpr ⟨trunk,ports true,disjoint true⟩,ports false,?_⟩
  rintro x u _ v rfl
  rcases List.mem_append.mp u with l|l
  · exact disjoint false _ l _ v rfl
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp l
  obtain ⟨y,_,e⟩ := List.mem_map.mp v
  simp [port] at e
  omega

#print axioms distinct
end FixedProbe
end Envelope
