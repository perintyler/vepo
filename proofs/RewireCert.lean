import RewireEnds
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Spares
abbrev Arcs := List (Nat × Nat)
abbrev edge (es : Arcs) : Graph := fun i j => (i,j)∈es
abbrev vis := ends 0 3
def height (r : Word) (i : Nat) := r[i]?.getD 0

structure Good (es : Arcs) : Prop where
  box : Box vis (edge es) 5
  dag : DAG (edge es)
  sink : Sink (edge es) 3
  near : Near (edge es) 0 3 3

def check (es : Arcs) (r : Word) (a b : Nat) : Bool :=
  es.all (fun (i,j) => decide (i<5 ∧ j<5 ∧ height r i=height r j+1)) &&
  decide (height r 3=0 ∧ (0,a)∈es ∧ (a,b)∈es ∧ (b,3)∈es)

theorem inspect {es : Arcs} {r : Word} (g : check es r a b=true) : Good es := by
  simp only [check,Bool.and_eq_true,List.all_eq_true,decide_eq_true_eq] at g
  obtain ⟨p,z,x,y,u⟩ := g
  have rank {i j k} (s : Route (edge es) i j k) : height r i=height r j+k := by
    induction s with
    | self => rfl
    | step e _ ih =>
      have := (p _ e).2.2
      simp only at this
      omega
  have route : Route (edge es) 0 3 3 := .step x (.step y (.step u (.self _)))
  refine ⟨⟨?_,fun i j t => ⟨(p _ t).1,(p _ t).2.1⟩⟩,?_,?_,route,?_⟩
  · intro i h
    rcases h with rfl|rfl <;> decide
  · intro i k s
    have := rank s
    omega
  · intro i e
    have := (p _ e).2.2
    simp only at this
    omega
  intro k t
  have := rank t
  have := rank route
  omega

theorem move {es fs : Arcs} (a : Good es) (b : Good fs) (p : One (edge es) (edge fs) x) :
    Steps vis 5 DAG (edge es) (edge fs) 1 :=
  .move a.box b.box a.dag b.dag p
    ((full (cut a.box) (cut b.box) (units _ _) (units _ _)).mpr
      (pureEnds a.near b.near a.sink b.sink))

#print axioms inspect
end Spares
end Rewire
end Envelope
