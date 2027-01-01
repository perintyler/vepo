import ViewSampleWeights
namespace Cache
namespace ViewSample
open ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable [DecidableEq K] [DecidableEq J]


def slot (K : Type) : Cap K := ⟨1,1,fun _ => 1⟩

theorem equalSample (m : mismatch xs f fine=none) (n : mismatch xs fine f=none) :
    scan xs ok f (slot K) fine (slot J)=none := by
  have z : excess (catalog xs ok f (slot K) fine) f (slot K) fine (slot J)=none := by
    unfold excess
    apply List.find?_eq_none.mpr
    intro l h
    have b : l.length≤1 := Nat.le_trans (listed.mp h).2 (Nat.min_le_left ..)
    have v : Fits (slot J) (pack fine l) := by
      cases l with
      | nil => simp [pack,Fits]
      | cons x t =>
        have e : t=[] := by simpa using b
        simp [e,pack,Fits,slot]
    simp [fitsIff.mpr v]
  simp only [scan,m,n,z]
  split <;> rfl

theorem detectMerge (p : Uniform E xs ok f fine) (m : mismatch xs f fine=none)
    (n : mismatch xs fine f=none) : Coarsens fine f ∨ Constant ok fine := by
  by_cases h : Coarsens fine f
  · exact .inl h
  obtain ⟨i,j,r,e⟩ := ViewMerge.merged h
  have v := (p (slot K) (slot J)).mp (equalSample m n)
  obtain ⟨u,b,w⟩ := ((ViewMerge.strict r e).mp v).2
  right
  intro a d x y
  have t := w _ ⟨a,x,by simp [slot,Fits],rfl⟩
  have s := w _ ⟨d,y,by simp [slot,Fits],rfl⟩
  have len : u.length≤1 := b.2.1
  cases u with
  | nil => cases t
  | cons k l =>
    have z : l=[] := by simpa using len
    simp [z] at t s
    exact t.trans s.symm

theorem law : Uniform E xs ok f fine ↔ Adequate xs ok f fine := by
  refine ⟨fun p => ⟨reach p,fun a m => ⟨detectSplit p a m,detectMerge p m⟩⟩,
    ViewSample.sufficient⟩

theorem allErrors : Uniform E xs ok f fine ↔ Uniform U xs ok f fine :=
  ViewSample.law.trans ViewSample.law.symm

#print axioms equalSample
#print axioms detectMerge
#print axioms law
#print axioms allErrors
end ViewSample
end Cache
