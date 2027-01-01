import ViewIndexCuts
namespace Cache
namespace ViewIndex
open ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable [DecidableEq K] [DecidableEq E]

local instance : DecidableEq (Except E K) := by
  intro x y
  cases x with
  | ok a =>
    cases y with
    | ok b => exact decidable_of_iff (a=b) ⟨fun e => congrArg Except.ok e,Except.ok.inj⟩
    | error _ => exact isFalse (by intro e;cases e)
  | error a =>
    cases y with
    | ok _ => exact isFalse (by intro e;cases e)
    | error b => exact decidable_of_iff (a=b) ⟨fun e => congrArg Except.error e,Except.error.inj⟩

def dispatch (ts : List (List (Event X E))) (f : X → K) (d : Nat)
    (g₀ : View K E → O) (s : O) :=
  let seen := index ts f d
  fun v => if v∈seen then g₀ v else s

theorem correct :
    dispatch ts f d g₀ s=reset (corpus ts) f d g₀ s := by
  funext v
  by_cases m : v∈index ts f d
  · rw [used (lookup.mp m)]
    simp [dispatch,m]
  rw [unseen (mt lookup.mpr m)]
  simp [dispatch,m]

def marks (ts us : List (List (Event X E))) (f : X → K) (d : Nat) :=
  let seen := index ts f d
  (Compile.graph us (observe f d) f).all fun a =>
    !(a.event.2) || decide (a.source∈seen)

omit [DecidableEq K] [DecidableEq E] in
theorem flag (f : X → K) (x : Event X E) : (encode f x).2=x.2 := by
  obtain ⟨x,b⟩ := x
  cases x <;> rfl

theorem check : marks ts us f d=true ↔ Supported (corpus ts) (corpus us) f d := by
  simp only [marks,List.all_eq_true,Bool.or_eq_true,Bool.not_eq_true',decide_eq_true_eq,lookup]
  constructor
  · intro h q x y m b
    have a : Edges (corpus us) (observe f d) f (observe f d q (x::y)) (encode f x)
        (observe f d (q++[x]) y) := ⟨q,x,y,m,rfl,rfl,rfl⟩
    rw [← Compile.edges] at a
    have z := h _ a
    exact z.resolve_left (by simp [flag,b])
  rintro p ⟨s,e,t⟩ m
  change relation _ s e t at m
  rw [Compile.edges] at m
  obtain ⟨q,x,y,u,rfl,rfl,rfl⟩ := m
  simp only [flag]
  cases b : x.2 with
  | false => exact .inl rfl
  | true => exact .inr (p q x y u b)

#print axioms correct
#print axioms flag
#print axioms check
end ViewIndex
end Cache
