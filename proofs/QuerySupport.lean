import NumberLaw
namespace Cache
namespace QueryBasis
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode Cache.Numbering
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A Q : Type} {obs : X → Q → A} {qs : List Q}
  {ts : List (List (Event X E))} {x y : X} {q : Q}

def sig (obs : X → Q → A) (qs : List Q) (x : X) := qs.map (obs x)

def Represents (l : List X) (f : X → K) (obs : X → Q → A) :=
  ∀ x∈l, ∀ y∈l, f x=f y ↔ ∀ q, obs x q=obs y q

def Enough (ts : List (List (Event X E))) (f : X → K) (obs : X → Q → A) (qs : List Q) :=
  ∀ x∈hits ts, ∀ y∈entries ts, f y≠f x → ∃ q∈qs, obs y q≠obs x q

def reads (_obs : X → Q → A) (qs : List Q) (bit : X → X → Q → Bool) (x y : X) :=
  qs.all (bit x y)

def Honest (ts : List (List (Event X E))) (obs : X → Q → A) (qs : List Q)
    (bit : X → X → Q → Bool) :=
  ∀ x∈hits ts, ∀ y∈entries ts, ∀ q∈qs, bit x y q=true ↔ obs y q=obs x q

variable {bit : X → X → Q → Bool}

theorem signature (h : Honest ts obs qs bit) :
    Exact ts (sig obs qs) (reads obs qs bit) := by
  intro x p y z
  rw [reads,List.all_eq_true,sig,sig,List.map_inj_left]
  exact ⟨fun e q t => (h x p y z q t).mp (e q t),fun e q t => (h x p y z q t).mpr (e q t)⟩

theorem criterion (r : Represents (entries ts) f obs) (h : Honest ts obs qs bit) :
    Faithful (corpus ts) f (number ts (reads obs qs bit)) ↔ Enough ts f obs qs := by
  classical
  constructor
  · intro a x p y z n
    apply Classical.byContradiction
    intro no
    apply n
    apply a.2 _ (hit.mp p) _ (got.mp z)
    apply (sameNumber (signature h) p z).mpr
    rw [sig,sig,List.map_inj_left]
    exact fun q t => Classical.byContradiction fun e => no ⟨q,t,e⟩
  intro e
  apply Numbering.faithful
  intro x p y z
  rw [reads,List.all_eq_true]
  constructor
  · intro b
    apply Classical.byContradiction
    intro n
    obtain ⟨q,v,t⟩ := e x p y z n
    exact t ((h x p y z q v).mp (b q v))
  exact fun u q t => (h x p y z q t).mpr ((r y z x (included p)).mp u q)

#print axioms signature
#print axioms criterion
end QueryBasis
end Cache
