import SuiteComplete
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

theorem finiteStable (h : Checked hi ids f) (T : Nat) :
    ∃ tests : List (Request ids f), tests.length≤(targets ids f).length ∧
      (∀ q ∈ tests, Ballot.Later T q) ∧
      ∀ es, es ⊆ hi → ∀ p : Policy ids f,
        ((∀ q ∈ tests, Ballot.sees p (expose ids es) q.val) ↔
          Substitutable (visible ids) (expose ids es) (expose ids hi)) := by
  have b : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded h (.inl rfl)
  let S := {r // r∈suite ids f}
  have e := fun r : S => realizeTest b (member h r.property).1 T
  let q := fun r : S => Classical.choose (e r)
  have l := fun r : S => Classical.choose_spec (e r)
  refine ⟨(suite ids f).attach.map q,by rw [List.length_map,List.length_attach];exact bound,?_,?_⟩
  · intro y u
    obtain ⟨r,_,rfl⟩ := List.mem_map.mp u
    exact (l r).1
  intro es a p
  rw [full (subBound b a) b unit unit]
  change _ ↔ Equivalent ids es hi
  rw [←complete h a]
  constructor
  · intro t r m
    exact ((l ⟨r,m⟩).2 _ (subBound b a) p).mp
      (t _ (List.mem_map.mpr ⟨⟨r,m⟩,List.mem_attach _ _,rfl⟩))
  intro t y u
  obtain ⟨r,_,rfl⟩ := List.mem_map.mp u
  exact ((l r).2 _ (subBound b a) p).mpr (t _ r.property)

#print axioms finiteStable
end Conformance
end Envelope
