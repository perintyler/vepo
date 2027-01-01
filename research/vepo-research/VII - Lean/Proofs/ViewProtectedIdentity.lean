import ViewProtectedCases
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

def Contains (xs : List X) (ok : X → Bool) := ∀ x, ok x=true → x∈xs
def Distinguishes (xs : List X) (f : X → K) :=
  ∀ x∈xs, ∀ y∈xs, f x=f y → x=y
def Detects (xs : List X) (f : X → K) := Distinguishes xs f → Coarsens f id

def Multiple (ok : X → Bool) := ∃ x y, ok x=true ∧ ok y=true ∧ x≠y

theorem containsIff (h : Identified ok f) : Reaches xs ok f ↔ Contains xs ok := by
  constructor
  · intro r x m
    obtain ⟨y,v,_,e⟩ := r x m
    exact h x m y e.symm ▸ v
  exact fun r x m => ⟨_,r x m,m,rfl⟩

theorem trivially : Identified ok (@id X) := fun _ _ _ h => h.symm

theorem varies (h : Identified ok f) : Multiple ok ↔ ¬ Constant ok f := by
  constructor
  · rintro ⟨x,y,m,n,d⟩ z
    exact d (h x m y (z x y m n)).symm
  intro z
  apply Classical.byContradiction
  intro m
  exact z (fun a b s t => congrArg f (Classical.byContradiction fun e => m ⟨a,b,s,t,e⟩))

variable [DecidableEq K] [DecidableEq X]

theorem clear : mismatch xs f id=none ↔ Distinguishes xs f := by
  refine ⟨fun h x m y v => agree h m v,?_⟩
  intro h
  cases p : mismatch xs f id with
  | none => rfl
  | some pair =>
    obtain ⟨i,j⟩ := pair
    obtain ⟨m,n,e,z⟩ := ViewMinimum.witness p
    exact (z (h i m j n e)).elim

theorem coherent : mismatch xs id f=none := by
  cases p : mismatch xs id f with
  | none => rfl
  | some pair =>
    obtain ⟨i,j⟩ := pair
    obtain ⟨e,z⟩ := found p
    exact (z (congrArg f e)).elim

theorem forward (h : Identified ok f) :
    Uniform E xs ok f id ↔ Contains xs ok ∧ ((∃ x, ok x=true) → Detects xs f) := by
  rw [ViewSample.law,Adequate,containsIff h]
  exact ⟨fun p => ⟨p.1,fun a g => (p.2 a (clear.mpr g)).1⟩,
    fun p => ⟨p.1,fun a m => ⟨p.2 a (clear.mp m),fun _ => .inl (fun _ _ e => congrArg f e)⟩⟩⟩

theorem reverse (h : Identified ok f) :
    Uniform E xs ok id f ↔ Contains xs ok ∧ (Multiple ok → Detects xs f) := by
  rw [ViewSample.law,Adequate,containsIff trivially]
  constructor
  · intro p
    refine ⟨p.1,?_⟩
    intro m g
    have t := (varies h).mp m
    obtain ⟨a,_,b,_⟩ := m
    exact ((p.2 ⟨a,b⟩ coherent).2 (clear.mpr g)).resolve_right
      t
  intro p
  refine ⟨p.1,fun _ _ => ⟨fun _ _ e => congrArg f e,fun q => ?_⟩⟩
  by_cases u : Constant ok f
  · exact .inr u
  exact .inl (p.2 ((varies h).mpr u) (clear.mp q))

#print axioms containsIff
#print axioms trivially
#print axioms varies
#print axioms clear
#print axioms coherent
#print axioms forward
#print axioms reverse
end ViewProtected
end Cache
