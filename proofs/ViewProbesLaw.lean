import ViewProbesSlot
namespace Cache
namespace ViewProbes
open ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

def Pass (E : Type) (xs : List X) (ok : X → Bool) (f : X → K) (fine : X → J)
    (c : Cap K) (cap : Cap J) :=
  scan xs ok f c fine cap=none → ViewBundle.Any E (AllowedHit ok) f c fine cap

def Suite (E : Type) (xs : List X) (ok : X → Bool) (f : X → K) (fine : X → J) :=
  (∀ a, ok a=true → Pass E xs ok f fine (onlyKey (f a)) (deny J)) ∧
  ((∃ a, ok a=true) → ∃ b, ok b=true ∧ Pass E xs ok f fine (onlyKey (f b)) (slot J)) ∧
  Pass E xs ok f fine (slot K) (slot J)

theorem reach (h : ∀ a, ok a=true → Pass E xs ok f fine (onlyKey (f a)) (deny J)) :
    Reaches xs ok f := by
  intro a t
  apply Classical.byContradiction
  intro missing
  have e : catalog xs ok f (onlyKey (f a)) fine=[] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro x m
    exact missing ⟨x,sampled m,(active m).1,cheap.mp (active m).2⟩
  have v := h a t (by simp [scan,e])
  have z := ViewBundle.need (zeroTest v) [a] (by simpa [AllowedHit])
    (by simpa [pack] using (cheap (v:=f a) (k:=f a)).mpr rfl)
  exact denied (fine a) (by simpa [pack] using z)

omit [DecidableEq K] [DecidableEq J] in
theorem merge (v : ViewBundle.Any E (AllowedHit ok) f (slot K) fine (slot J)) :
    Coarsens fine f ∨ Constant ok fine := by
  by_cases h : Coarsens fine f
  · exact .inl h
  obtain ⟨i,j,r,e⟩ := ViewMerge.merged h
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

theorem complete (s : Suite E xs ok f fine) : Adequate xs ok f fine := by
  refine ⟨ViewProbes.reach s.1,?_⟩
  intro t m
  obtain ⟨b,z,p⟩ := s.2.1 t
  exact ⟨obstruction (zeroTest (p (single m _))) ⟨b,z,cheap.mpr rfl⟩,
    fun n => merge (s.2.2 (equalSample m n))⟩

theorem suite (s : ∀ c cap, Tiny c → Tiny cap → Pass E xs ok f fine c cap) :
    Suite E xs ok f fine := by
  refine ⟨fun _ _ => s _ _ (okOnly _) (okDeny _),?_,s _ _ (okSlot _) (okSlot _)⟩
  rintro ⟨x,m⟩
  exact ⟨x,m,s _ _ (okOnly _) (okSlot _)⟩

theorem law : Uniform E xs ok f fine ↔ Suite E xs ok f fine :=
  ⟨fun u => suite (fun c cap _ _ => (u c cap).mp),
    fun v => ViewSample.sufficient (ViewProbes.complete v)⟩

theorem tinyLaw : Uniform E xs ok f fine ↔
    ∀ c cap, Tiny c → Tiny cap → Pass E xs ok f fine c cap :=
  ⟨fun u c cap _ _ => (u c cap).mp,fun s => ViewProbes.law.mpr (suite s)⟩

#print axioms reach
#print axioms merge
#print axioms complete
#print axioms suite
#print axioms law
#print axioms tinyLaw
end ViewProbes
end Cache
