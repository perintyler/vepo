import RewireChain
import AtomicLock
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
namespace Example
variable {u v : Bool}

def parents (u : Bool) : Nat → Word
  | 3 => [1,8,if u then 13 else 14]
  | 4 => [2,12,if u then 17 else 16]
  | 5 => [2]
  | 6 => [5]
  | 7 => [6]
  | 8 => [7]
  | 9 => [1]
  | 10 => [9]
  | 11 => [10]
  | 12 => [11]
  | 13 => [0]
  | 14 => [13]
  | 15 => [0]
  | 16 => [15]
  | 17 => [16]
  | _ => []

def arc (u : Bool) (i j : Nat) := j ∈ parents u i

def height (i : Nat) := if i=3 ∨ i=4 then 5
  else if i<3 then 0 else if i<13 then (i-5)%4+1 else if i<15 then i-12 else i-14

theorem ordered (h : arc u x y) : x<18 ∧ y<18 ∧ height y < height x := by
  unfold arc parents at h
  split at h <;> simp at h <;> unfold height <;> grind

theorem fixed (x : Nat) (p : x≠3) (q : x≠4) : parents false x=parents true x := by
  unfold parents;split <;> grind

theorem finite (h : Route (arc u) x y n) : n + height y ≤ height x ∧ (x<18 → y<18) := by
  induction h with
  | self => simp
  | step e _ ih => have := ordered e;omega

def paths (u : Bool) : Nat → Nat → List (Nat × Nat)
  | 0,i => [(i,0)]
  | k+1,i => (i,0)::(parents u i).flatMap
    (fun j => (paths u k j).map (fun p => (p.1,p.2+1)))

theorem sound (h : (y,n) ∈ paths u a x) : Route (arc u) x y n := by
  induction a generalizing x y n with
  | zero =>
    simp [paths] at h
    obtain ⟨rfl,rfl⟩ := h
    exact .self _
  | succ a ih =>
    rw [paths,List.mem_cons] at h
    rcases h with e|h
    · cases e;exact .self _
    obtain ⟨j,v,t⟩ := List.mem_flatMap.mp h
    obtain ⟨⟨i,k⟩,r,e⟩ := List.mem_map.mp t
    cases e
    exact .step v (ih r)

theorem complete (h : Route (arc u) x y n) (b : n≤a) : (y,n) ∈ paths u a x := by
  induction h generalizing a with
  | self => cases a <;> simp [paths]
  | @step x j z n e r ih =>
    cases a with
    | zero => omega
    | succ a =>
      rw [paths]
      exact List.mem_cons_of_mem _ (List.mem_flatMap.mpr
        ⟨j,e,List.mem_map.mpr ⟨(z,n),ih (by omega),rfl⟩⟩)

#print axioms ordered
#print axioms complete
end Example
end Rewire
end Envelope
