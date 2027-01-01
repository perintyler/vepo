import GraphExpand
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

theorem classify (h : Used (vis m) (row m a) x j) :
    j=x ∨ ∃ i, j=sink m i ∧ Used (Scalar.domain m) (Scalar.data m a) (source m x) i := by
  obtain ⟨w,o,p,l,n,b⟩ := h
  by_cases d : Mixed w
  · obtain ⟨i,rfl⟩ := shared d b.1
    obtain ⟨k,g,_⟩ := down o b
    exact .inr ⟨i,rfl,project m w,translated o,List.mem_map_of_mem p,by simpa [project] using l,k,g⟩
  have y := single a (o x p) p (fun z t => Classical.byContradiction fun e => d ⟨z,t,x,p,e⟩)
  exact .inl (unique b y).1

theorem usedSink (h : Used (vis m) (row m a) x (sink m i)) :
    Used (Scalar.domain m) (Scalar.data m a) (source m x) i := by
  have l := Cells.visible h
  obtain e|⟨k,e,y⟩ := classify h
  · unfold vis sink at *
    omega
  unfold sink at e
  exact (Nat.add_left_cancel e).symm ▸ y

def hidden (m : Nat) (e : Seed) :=
  Seed.mk (sink m e.label) (expand m e.input) (e.score+e.score+(expand m e.input).length)
def diag (x : Nat) := Seed.mk x [x,x] 0
def book (m : Nat) :=
  (List.range (N m)).map diag ++ (Scalar.saved m).map (hidden m)

theorem hasZero {e : Seed} (b : e ∈ Scalar.saved m) : 0 ∈ e.input := by
  simp only [Scalar.saved,List.mem_cons,List.mem_map] at b
  rcases b with rfl|rfl|⟨i,_,rfl⟩
  · exact (Scalar.member (by omega)).mpr (Nat.zero_le _)
  · exact (Scalar.member (by decide)).mpr (Nat.zero_le _)
  exact List.mem_cons_self

theorem certificate (l : 0<m) (a : Nat) : Book (vis m) (row m a) (book m) := by
  constructor
  · intro e r
    rcases List.mem_append.mp r with h|h
    · obtain ⟨x,g,rfl⟩ := List.mem_map.mp h
      have u : vis m x := List.mem_range.mp g
      have b : Best (row m a) [x,x] x 0 := single a u (by simp) (by simp)
      refine ⟨⟨by simp [diag,Over,u],⟨by simp [diag],_,b⟩,?_⟩,b⟩
      intro y t
      rcases classify t with z|⟨i,z,_⟩
      · exact List.mem_cons.mpr (.inl z.symm)
      change x=sink m i at z
      unfold sink vis at *
      omega
    obtain ⟨d,g,rfl⟩ := List.mem_map.mp h
    obtain ⟨⟨o,p,f⟩,t⟩ := (Scalar.cache a l).correct _ g
    have b := seedBest o (hasZero g) t
    refine ⟨⟨(expanded o).1,⟨?_,_,b⟩,fun _ z => allCopies (f _ (usedSink z))⟩,b⟩
    have := p.1
    simp [hidden,expand];omega
  intro x i h
  rcases classify h with rfl|⟨j,rfl,t⟩
  · exact ⟨diag i,List.mem_append_left _
      (List.mem_map.mpr ⟨i,List.mem_range.mpr (show vis m i from Cells.visible h),rfl⟩),rfl⟩
  obtain ⟨d,g,rfl⟩ := (Scalar.cache a l).covers _ _ t
  exact ⟨hidden m d,List.mem_append_right _ (List.mem_map.mpr ⟨d,g,rfl⟩),rfl⟩

#print axioms certificate
end QueryDAG
end Envelope
