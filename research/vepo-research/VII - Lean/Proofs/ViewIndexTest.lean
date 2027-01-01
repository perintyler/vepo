import ViewIndexFinite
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

variable [DecidableEq O]

omit [DecidableEq O] [DecidableEq K] [DecidableEq E] in
theorem larger : Enlarge (corpus ts) (corpus (ts++us)) :=
  fun _ m => List.mem_append.mpr (.inl m)

omit [DecidableEq O] [DecidableEq K] [DecidableEq E] in
theorem split :
    Supported (corpus ts) (corpus (ts++us)) f d ↔ Supported (corpus ts) (corpus us) f d := by
  constructor
  · exact fun h q x t m => h q x t (List.mem_append.mpr (.inr m))
  intro h q x t m p
  rcases List.mem_append.mp m with hq|hq
  · exact ⟨q,x::t,hq,rfl⟩
  exact h q x t hq p

def valid (ts us : List (List (Event X E))) (f : X → K) (d : Nat)
    (g₀ : View K E → O) (c : Cap K) :=
  Compile.test ts (old f d g₀) f c && marks ts us f d

theorem factor (a : Init (corpus ts) (old f (d+1) g₀) s) :
    valid ts us f (d+1) g₀ c =
      Compile.test (ts++us) (old f (d+1) (dispatch ts f (d+1) g₀ s)) f c := by
  apply Bool.eq_iff_iff.mpr
  rw [correct,valid,Bool.and_eq_true,Compile.law,Compile.law,check,← split]
  constructor
  · rintro ⟨⟨u,p⟩,m⟩
    exact ⟨u,(ViewReset.law larger a).mpr ⟨p,m⟩⟩
  rintro ⟨u,p⟩
  obtain ⟨y,h⟩ := (ViewReset.law larger a).mp p
  exact ⟨⟨u,y⟩,h⟩

theorem witness (a : Init (corpus ts) (old f (d+1) g₀) s)
    (h : valid ts us f (d+1) g₀ c=true) :
    Follows (corpus (ts++us)) (old f (d+1) (dispatch ts f (d+1) g₀ s))
      f c (Compile.policy ts (old f (d+1) g₀) f) := by
  rw [correct]
  apply (ViewReset.law larger a).mpr
  rw [valid,Bool.and_eq_true,check] at h
  exact ⟨Compile.witness h.1,split.mpr h.2⟩

#print axioms larger
#print axioms split
#print axioms factor
#print axioms witness
end ViewIndex
end Cache
