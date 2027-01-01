import ViewSwitchGap
namespace Cache
namespace ViewShared
open ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {p : View K E → List K} {D : Label X E Nat}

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

def firstDepth (ts us : List (List (Event X E))) (f : X → K) (w : List (Event X E))
    (c : Cap K) := (depths ts us f w c).head?.getD 0

def joint (ts us : List (List (Event X E))) (f : X → K) (w : List (Event X E))
    (c : Cap K) :=
  let d := firstDepth ts us f w c
  liftPolicy d (ViewLoop.resident ts us f d id (observe f d [] w))

theorem earliest (a : w∈ts) (b : Can (corpus ts) (corpus us) f (fun _ => id) w c n) :
    accepts ts us f w c (firstDepth ts us f w c)=true ∧ firstDepth ts us f w c≤n := by
  have t := (ViewInterval.law a).mpr b
  have r : (depths ts us f w c).Pairwise (· < ·) :=
    List.Pairwise.filter _ List.pairwise_lt_range
  unfold firstDepth
  cases e : depths ts us f w c with
  | nil => rw [e] at t;cases t
  | cons d l =>
    have j : d ∈ depths ts us f w c := by rw [e];simp
    refine ⟨(List.mem_filter.mp j).2,?_⟩
    change d≤n
    rw [e] at t r
    rcases List.mem_cons.mp t with h|h
    · omega
    have z := (List.pairwise_cons.mp r).1 _ h
    omega

theorem startPolicy (a : w∈ts) (h : accepts ts us f w c d=true) :
    Follows (union (corpus ts) (corpus us)) (labelAt (corpus ts) f w d) f c
      (ViewLoop.resident ts us f d id (observe f d [] w)) := by
  unfold accepts at h
  have v := ViewLoop.witness ⟨w,a,rfl⟩ h
  rw [ViewLoop.unite,ViewIndex.correct] at v
  exact v

theorem fixed (a : w∈ts) :
    accepts ts us f w c n=true ↔
    Follows (union (corpus ts) (corpus us)) (labelAt (corpus ts) f w n) f c
      (joint ts us f w c) := by
  rw [ViewInterval.correct a]
  refine ⟨?_,fun h => ⟨_,h⟩⟩
  intro b
  obtain ⟨u,r⟩ := earliest a b
  exact carry a r (startPolicy a u) (ViewInterval.necessary a b).2

theorem scheduled (a : w∈ts) (h : Good (corpus ts) (corpus us) f w c D)
    (r : Pace (union (corpus ts) (corpus us)) D) :
    Follows (union (corpus ts) (corpus us)) (mixed (corpus ts) f w D) f c
      (joint ts us f w c) := by
  have t := (earliest a (h [] w (.inl a))).1
  have z : Above (union (corpus ts) (corpus us)) D (firstDepth ts us f w c) :=
    fun q y m => (earliest a (h q y m)).2
  apply (paced a (startPolicy a t) z r).mpr
  exact fun q x y m => (ViewInterval.necessary a (h _ _ m)).2 q x y m

#print axioms earliest
#print axioms startPolicy
#print axioms fixed
#print axioms scheduled
end ViewShared
end Cache
