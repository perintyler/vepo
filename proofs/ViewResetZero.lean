import ViewResetLaw
namespace Cache
namespace ViewReset
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

def a0 : Event Nat Unit := (.ok 0,false)
def a1 : Event Nat Unit := (.ok 0,true)
def first (x : List (Event Nat Unit)) := x=[a0]
def both (x : List (Event Nat Unit)) := first x ∨ x=[a0,a1]
def blur (_ : View Nat Unit) := ()

theorem includes : Enlarge first both := fun _ h => .inl h

theorem knownHit : Supported first both id 0 := by
  intro q e t m h
  have z : (q++e::t).length≤2 := by
    rcases m with p|p
    · rw [show q++e::t=[a0] from p];decide
    rw [p];decide
  cases q with
  | nil => exact ⟨[],[a0],rfl,rfl⟩
  | cons x q =>
    simp at z
    obtain ⟨rfl,rfl⟩ : q=[] ∧ t=[] :=
      ⟨List.eq_nil_of_length_eq_zero (by omega),List.eq_nil_of_length_eq_zero (by omega)⟩
    have v : x=a0 := by simp [both,first] at m;exact m.1
    subst x
    exact ⟨[a0],[],rfl,rfl⟩

theorem oldOK (c : Cap Nat) :
    ∃ u, Follows first (old id 0 blur) id c u := by
  refine ⟨fun _ => [],fun _ _ => rfl,fun _ _ _ => by simp [Fits],?_⟩
  intro q e t m
  have a := congrArg List.length (show q++e::t=[a0] from m)
  simp at a
  obtain ⟨rfl,rfl⟩ : q=[] ∧ t=[] :=
    ⟨List.eq_nil_of_length_eq_zero (by omega),List.eq_nil_of_length_eq_zero (by omega)⟩
  have e0 : e=a0 := by simpa [first] using m
  subst e
  exact ⟨True.intro,by simp [Allowed]⟩

theorem clash (c : Cap Nat) : ¬∃ u, Follows both (revised first id 0 blur ()) id c u := by
  rintro ⟨u,h⟩
  have v : u ()=[] := h.1 [a0] (.inl rfl)
  have w : 0∈u () := (h.2.2 [a0] a1 [] (.inr rfl)).1
  rw [v] at w
  cases w

#print axioms includes
#print axioms knownHit
#print axioms oldOK
#print axioms clash
end ViewReset
end Cache
