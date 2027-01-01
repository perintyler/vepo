import CutAugment
namespace CutModel
namespace Flow

structure Solution where
  x : Bits
  h : Bits
  rest : Edges
  steps : Nat

def probe : Bits := fun _ => false

def budget (es : Edges) := (cost probe probe es).toNat

theorem drop {es fs : Edges} {p : Pin} (a : search start es=.push p fs) :
    budget fs<budget es := by
  have z := augment es
  rw [a] at z
  have e := z probe probe
  have := nonneg fs probe probe
  unfold budget
  omega

def solve (es : Edges) : Solution :=
  match _a : search start es with
  | .close x h => ⟨x,h,es,0⟩
  | .push _ fs =>
    let r := solve fs
    {r with steps := r.steps+1}
termination_by budget es
decreasing_by exact drop _a

theorem invariant (es : Edges) :
    cost (solve es).x (solve es).h (solve es).rest=0 ∧
    ∀ x h, cost x h es=cost x h (solve es).rest+(solve es).steps := by
  have z := augment es
  rw [solve]
  split
  · rename_i x h a
    rw [a] at z
    exact ⟨z,fun _ _ => by simp⟩
  rename_i p fs a
  rw [a] at z
  obtain ⟨u,v⟩ := invariant fs
  refine ⟨u,?_⟩
  intro x h
  have := z x h
  specialize v x h
  simp only
  omega
termination_by budget es
decreasing_by exact drop (by assumption)

theorem optimum (g : Net) :
    let r := solve g.arcs
    value g r.x r.h=g.offset+r.steps ∧
    ∀ x h, (r.steps : Int)≤cost x h g.arcs ∧ value g r.x r.h ≤ value g x h := by
  obtain ⟨a,b⟩ := invariant g.arcs
  have p := b (solve g.arcs).x (solve g.arcs).h
  rw [a] at p
  simp only [value]
  constructor
  · omega
  intro x h
  specialize b x h
  have := nonneg (solve g.arcs).rest x h
  omega

#print axioms invariant
#print axioms optimum
end Flow
end CutModel
