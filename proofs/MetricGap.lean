import MetricWidth
import RewirePlanner
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}
namespace Gap
variable {u : Bool}

def cap (m : Nat) (u : Bool) := if u then m+1 else m
def parents (m : Nat) (u : Bool) (x : Nat) :=
  if x<m then List.range (cap m u) else []
abbrev graph (m : Nat) (u : Bool) := Planner.arcs (parents m u)
def costs (m : Nat) (u : Bool) : Winners.Table := fun i j =>
  if i=j then some 0 else if j<cap m u then some 1 else none
abbrev starts (m : Nat) := List.range m

theorem arc : graph m u i j ↔ i<m ∧ j<cap m u := by
  simp [graph,Planner.arcs,parents]

theorem box (m u) : Box (visible (starts m)) (graph m u) (m+1) := by
  refine ⟨fun i p => Nat.lt_succ_of_lt (List.mem_range.mp p),?_⟩
  intro i j p
  obtain ⟨a,b⟩ := arc.mp p
  unfold cap at b;split at b <;> omega

theorem destination (t : Route (graph m u) i j n) : i=j ∨ j<cap m u := by
  induction t with
  | self => exact .inl rfl
  | step e _ ih =>
    rcases ih with rfl|l
    · exact .inr (arc.mp e).2
    exact .inr l

theorem realization (m u) : Planner.Realizes (starts m) (m+1) (graph m u) (costs m u) := by
  intro i p j _ n
  have a := List.mem_range.mp p
  by_cases e : i=j
  · subst j
    simp only [costs,ite_true,Option.some.injEq]
    constructor
    · rintro rfl;exact ⟨.self _,fun _ _ => Nat.zero_le _⟩
    exact fun t => Nat.le_antisymm (Nat.zero_le _) (t.2 _ (.self _))
  have l (k) (s : Route (graph m u) i j k) : 1≤k := by
    cases s
    · contradiction
    omega
  simp only [costs,e,ite_false]
  constructor
  · intro t
    split at t
    · rename_i b
      obtain rfl := Option.some.inj t
      exact ⟨.step (arc.mpr ⟨a,b⟩) (.self _),l⟩
    contradiction
  intro t
  have d := (destination t.1).resolve_left e
  rw [ite_eq_left d]
  exact congrArg some (Nat.le_antisymm (l _ t.1) (t.2 _ (.step (arc.mpr ⟨a,d⟩) (.self _))))

theorem metric (m u) : Metric (starts m) (m+1) (costs m u) :=
  necessary (box m u).1 (realization m u)

#print axioms realization
end Gap
end Width
end Geometry
end Rewire
end Envelope
