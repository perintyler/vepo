import CorpusBoundary
namespace Cache
namespace Recode
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {L : List (Event X E) → Prop} {g : Label X E O}
  {r : X → J} {s : O} {k : K} {j : J} {c : Cap J} {x : X}

def Demand (L : List (Event X E) → Prop) (x : X) :=
  ∃ q t, L (q++(.ok x,true)::t)

def Acquired (L : List (Event X E) → Prop) (x : X) :=
  ∃ q b t, L (q++(.ok x,b)::t)

def Merges (L : List (Event X E) → Prop) (f : X → K) (r : X → J) :=
  ∀ x, Demand L x → ∀ y, Acquired L y → f y=f x → r y=r x

theorem success (a : Demand L x) : Acquired L x :=
  let ⟨q,t,m⟩ := a
  ⟨q,true,t,m⟩

theorem supply (a : Merges L f r) (h : Forced (Edges L g r) s j) :
    ∃ x, Demand L x ∧ r x=j ∧ Forced (Edges L g f) s (f x) := by
  induction h with
  | hit m =>
    obtain ⟨q,⟨v,b⟩,t,l,rfl,w,rfl⟩ := m
    cases v with
    | error => cases w
    | ok y =>
      simp only [Cache.encode,Prod.mk.injEq,Except.ok.injEq] at w
      obtain ⟨rfl,rfl⟩ := w
      exact ⟨y,⟨q,t,l⟩,rfl,.hit ⟨_,_,_,l,rfl,rfl,rfl⟩⟩
  | back m no _ ih =>
    obtain ⟨q,⟨v,b⟩,t,l,rfl,rfl,rfl⟩ := m
    obtain ⟨y,d,rfl,u⟩ := ih
    refine ⟨y,d,rfl,.back (e:=Cache.encode f (v,b)) ⟨q,_,t,l,rfl,rfl,rfl⟩ ?_ u⟩
    cases v with
    | error => simp [Cache.encode]
    | ok z =>
      intro e
      exact no (congrArg Except.ok (a y d z ⟨q,b,t,l⟩ (Except.ok.inj e)))

theorem owns (h : Forced (Edges L g f) s k) : ∃ x, Demand L x ∧ f x=k := by
  obtain ⟨x,y,z,_⟩ := supply (fun _ _ _ _ e => e) h
  exact ⟨x,y,z⟩

#print axioms success
#print axioms supply
#print axioms owns
end Recode
end Cache
