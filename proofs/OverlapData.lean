import LinearBudget
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}
namespace Overlap
variable {u v : Bool}

def vis (x : Nat) := x=5 ∨ x=6 ∨ x=7 ∨ x=8

def parents (u : Bool) (x : Nat) : Word :=
  if x=5 then [1,3,9] else if x=6 then [2,4,11] else
  if x=7 then [1,2,13] else if x=8 then [3,4,14] else
  if x=9 then [0,10] else if x=10 then [2,4] else if x=11 then [0,12] else
  if x=12 then [1,3] else if (x=13 ∧ u=false) ∨ (x=14 ∧ u=true) then [0] else []

def arc (u : Bool) := Planner.arcs (parents u)
abbrev graph (u : Bool) := row vis (arc u)

def rank (x : Nat) :=
  if 5≤x ∧ x≤8 then 3 else if x=9 ∨ x=11 then 2 else if 10≤x then 1 else 0

theorem bounds (p : arc u x y) : x<15 ∧ y<15 ∧ rank y < rank x := by
  simp only [arc,Planner.arcs,parents] at p
  repeat' split at p
  all_goals simp at p <;> unfold rank <;> grind

theorem box (u : Bool) : Box vis (arc u) 15 :=
  ⟨by simp [vis],fun _ _ e => ⟨(bounds e).1,(bounds e).2.1⟩⟩

theorem decreasing (p : Route (arc u) x y n) : n+rank y≤rank x := by
  induction p with
  | self => simp
  | step e _ ih => have := (bounds e).2.2;omega

theorem acyclic (u : Bool) : DAG (arc u) := fun _ _ p => by have := decreasing p; omega

def paths (u : Bool) : Nat → Nat → List (Nat × Nat)
  | 0,i => [(i,0)]
  | k+1,i => (i,0)::(parents u i).flatMap
    (fun j => (paths u k j).map fun p => (p.1,p.2+1))

theorem sound (h : (y,n)∈paths u a x) : Route (arc u) x y n := by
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
    obtain ⟨⟨i,k⟩,s,e⟩ := List.mem_map.mp t
    cases e
    exact .step v (ih s)

theorem complete (p : Route (arc u) x y n) (l : n≤a) : (y,n)∈paths u a x := by
  induction p generalizing a with
  | self => cases a <;> simp [paths]
  | @step i j z k e _ ih =>
    cases a with
    | zero => omega
    | succ a =>
      rw [paths]
      exact List.mem_cons_of_mem _ (List.mem_flatMap.mpr ⟨j,e,
        List.mem_map.mpr ⟨(z,k),ih (by omega),rfl⟩⟩)

theorem lookup (h : vis x) : Route (arc u) x y n ↔ (y,n)∈paths u 3 x := by
  refine ⟨fun p => complete p ?_,sound⟩
  have := decreasing p
  have t : rank x=3 := by unfold vis at h;unfold rank;grind
  omega

#print axioms lookup
end Overlap
end Linear
end Rewire
end Envelope
