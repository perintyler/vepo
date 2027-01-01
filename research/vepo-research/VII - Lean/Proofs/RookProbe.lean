import Std
namespace Rook
abbrev Probe := Nat × Nat
variable {M n i j k l : Nat} {bs cs : List Probe}

def seen (p : Probe) (i j : Nat) := p.1=i ∨ p.2=j

def grid (M n : Nat) (bs : List Probe) :=
  ∀ i j k l, i<M → j<n → k<M → l<n →
    (∀ p∈bs, seen p i j ↔ seen p k l) → i=k ∧ j=l

def separates (n : Nat) := grid n n

def flip (bs : List Probe) := bs.map Prod.swap

def localTo (bs : List Probe) (i j : Nat) := ∀ p∈bs, p.1=i → p.2=j

theorem twice (bs : List Probe) : flip (flip bs)=bs := by
  simp [flip,List.map_map,Function.comp_def]

theorem transposed (a : grid M n bs) : grid n M (flip bs) := by
  intro i j k l x y z w e
  apply And.symm
  apply a _ _ _ _ y x w z
  intro p m
  simpa [seen,or_comm] using e _ (List.mem_map_of_mem (f:=Prod.swap) m)

theorem reverse : localTo (flip bs) i j ↔ ∀ p∈bs, p.2=i → p.1=j := by
  constructor
  · exact fun h p m => h p.swap (List.mem_map_of_mem m)
  intro h q e
  obtain ⟨p,m,rfl⟩ := List.mem_map.mp e
  exact h _ m

theorem single (a : grid M n bs) (x : i<M) (y : j<n) (z : k<M)
    (b : localTo bs i j) (c : localTo bs k j) : i=k := by
  refine (a i j k j x y z y ?_).1
  intro p m
  exact ⟨fun h => Or.inr (h.elim (b p m) id),fun h => Or.inr (h.elim (c p m) id)⟩

def aligned (bs : List Probe) (i j : Nat) := localTo bs i j ∧ localTo (flip bs) j i

theorem onePair (a : grid M n bs) (x : i<M) (y : j<n) (z : k<M) (w : l<n)
    (b : aligned bs i j) (c : aligned bs k l) : i=k ∧ j=l := by
  have r := a i l k j x w z y (by
    intro p m
    exact ⟨fun h => Or.symm (h.imp (b.1 _ m) (reverse.mp c.2 _ m)),
      fun h => Or.symm (h.imp (c.1 _ m) (reverse.mp b.2 _ m))⟩)
  exact ⟨r.1,r.2.symm⟩

#print axioms onePair
end Rook
