import ViewIntervalBound
namespace Cache
namespace ViewInterval
open ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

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

def limit : List (List (Event X E)) → Nat
  | [] => 0
  | t::ts => max t.length (limit ts)

omit [DecidableEq K] [DecidableEq E] in
theorem bounds : Bounded (corpus ts) (limit ts) := by
  induction ts with
  | nil => simp [Bounded,corpus]
  | cons t ts ih =>
    intro r a
    rcases List.mem_cons.mp a with rfl|h
    · exact Nat.le_max_left _ _
    exact Nat.le_trans (ih r h) (Nat.le_max_right _ _)

def accepts (ts us : List (List (Event X E))) (f : X → K)
    (w : List (Event X E)) (c : Cap K) (d : Nat) :=
  ViewLoop.run ts us f d id (observe f d [] w) c

theorem correct (a : w ∈ ts) :
    accepts ts us f w c d=true ↔ Can (corpus ts) (corpus us) f (fun _ => id) w c d := by
  rw [accepts,ViewLoop.law (s:=observe f d [] w) ⟨w,a,rfl⟩,Compile.law,unite,ViewIndex.correct]
  rfl

def depths (ts us : List (List (Event X E))) (f : X → K)
    (w : List (Event X E)) (c : Cap K) :=
  (List.range (limit ts+1)).filter (accepts ts us f w c)

theorem law (a : w ∈ ts) :
    min d (limit ts) ∈ depths ts us f w c ↔
      Can (corpus ts) (corpus us) f (fun _ => id) w c d := by
  rw [depths,List.mem_filter,List.mem_range,correct a,and_iff_right (by omega)]
  rcases Nat.le_total d (limit ts) with h|h
  · rw [Nat.min_eq_left h]
  rw [Nat.min_eq_right h]
  exact (stabilize (L:=corpus ts) a bounds h).symm

theorem someDepth (a : w ∈ ts) :
    depths ts us f w c ≠ [] ↔ ∃ d, Can (corpus ts) (corpus us) f (fun _ => id) w c d := by
  constructor
  · intro h
    obtain ⟨d,v⟩ := List.exists_mem_of_ne_nil _ h
    exact ⟨d,(correct a).mp (List.mem_filter.mp v).2⟩
  rintro ⟨d,h⟩
  exact List.ne_nil_of_mem ((law a).mpr h)

theorem tail (a : w ∈ ts) :
    limit ts ∈ depths ts us f w c ↔
      ∀ d, limit ts≤d → Can (corpus ts) (corpus us) f (fun _ => id) w c d := by
  simp only [← law a]
  exact ⟨fun h _ z => by rwa [Nat.min_eq_right z],fun h => by simpa using h _ (Nat.le_refl _)⟩

#print axioms bounds
#print axioms correct
#print axioms law
#print axioms someDepth
#print axioms tail
end ViewInterval
end Cache
