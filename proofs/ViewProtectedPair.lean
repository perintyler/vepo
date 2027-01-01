import ViewMinimumScan
namespace Cache
namespace ViewProtected
open ViewMinimum ViewProbes ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {J : Type} {fine : X → J} {cap : Cap J} {proj : J → K}
  {projector : View J E → View K E}

variable {T : X → Prop} {l : List X}

variable {i j a b : X}

variable {xs ys : List X} {ok : X → Bool}

variable {bs : List X}

def Protected (ok : X → Bool) (f : X → K) (fine : X → J) :=
  ∀ x, ok x=true → ∀ y, f x=f y ↔ fine x=fine y

def Identified (ok : X → Bool) (f : X → K) :=
  ∀ x, ok x=true → ∀ y, f x=f y → y=x

def Stable (ok : X → Bool) (f : X → K) (fine : X → J) :=
  (∃ x, ok x=true) → Coarsens f fine ∧ (Coarsens fine f ∨ Constant ok fine)

theorem protect (h : Identified ok f) (v : Identified ok fine) : Protected ok f fine := by
  intro x e y
  exact ⟨fun b => congrArg fine (h x e y b).symm,fun b => congrArg f (v x e y b).symm⟩

theorem flip (p : Protected ok f fine) : Protected ok fine f :=
  fun x e y => (p x e y).symm

theorem blocked (p : Protected ok f fine) (e : f i=f j) (s : fine i≠fine j) :
    ok i=false ∧ ok j=false := by
  constructor
  · cases h : ok i
    · rfl
    exact (s ((p i h j).mp e)).elim
  cases h : ok j
  · rfl
  exact (s ((p j h i).mp e.symm).symm).elim

variable [DecidableEq K] [DecidableEq J]

theorem mismatchCost (p : Protected ok f fine) (b : Basis bs ok f) (r : Reaches xs ok f)
    (m : mismatch xs f fine≠none) : bs.length+2≤xs.length := by
  cases t : mismatch xs f fine with
  | none => exact (m t).elim
  | some pair =>
    obtain ⟨i,j⟩ := pair
    obtain ⟨u,v,e,z⟩ := ViewMinimum.witness t
    obtain ⟨d,h⟩ := blocked p e z
    exact ViewMinimum.two b r u v d h (fun a => z (congrArg fine a))

theorem reverseCost (p : Protected ok f fine) (b : Basis bs ok f) (r : Reaches xs ok f)
    (m : mismatch xs fine f≠none) : bs.length+2≤xs.length := by
  cases t : mismatch xs fine f with
  | none => exact (m t).elim
  | some pair =>
    obtain ⟨i,j⟩ := pair
    obtain ⟨u,v,e,z⟩ := ViewMinimum.witness t
    obtain ⟨d,h⟩ := blocked (flip p) e z
    exact ViewMinimum.two b r u v d h (fun a => z (congrArg f a))

theorem gap (p : Protected ok f fine) (b : Basis bs ok f) (r : Adequate xs ok f fine)
    (m : ¬Stable ok f fine) : bs.length+2≤xs.length := by
  by_cases u : mismatch xs f fine=none
  · by_cases v : mismatch xs fine f=none
    · exact (m (fun h => ⟨(r.2 h u).1,(r.2 h u).2 v⟩)).elim
    exact reverseCost p b r.1 v
  exact mismatchCost p b r.1 u

#print axioms protect
#print axioms flip
#print axioms blocked
#print axioms mismatchCost
#print axioms reverseCost
#print axioms gap
end ViewProtected
end Cache
