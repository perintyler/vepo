import BudgetCorpus
namespace Cache
namespace Support
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {Q A : Type} {ts : List (List (Event X E))}

def entries (ts : List (List (Event X E))) :=
  ts.flatMap (fun t => t.filterMap (fun e => e.1.toOption))

def Answers (ts : List (List (Event X E))) (f : X → K) (obs : X → Q → A)
    (dec : K → Q → A) :=
  ∀ t∈ts, ∀ q, (t.map (encode f)).map (value dec q) = t.map (value obs q)

theorem acquired {x : X} :
    x∈entries ts ↔ ∃ t∈ts, ∃ b, (.ok x,b)∈t := by
  simp only [entries,List.mem_flatMap,List.mem_filterMap]
  constructor
  · rintro ⟨t,p,⟨a,b⟩,r,z⟩
    cases a with
    | error => cases z
    | ok y =>
      change some y=some x at z
      cases z
      exact ⟨t,p,b,r⟩
  rintro ⟨t,p,b,r⟩
  exact ⟨t,p,_,r,rfl⟩

theorem law {obs : X → Q → A} {dec : K → Q → A} :
    Answers ts f obs dec ↔ ∀ x∈entries ts, ∀ q, dec (f x) q = obs x q := by
  simp only [Answers,List.map_map,List.map_inj_left,Function.comp_apply]
  constructor
  · intro h x p q
    obtain ⟨t,v,b,r⟩ := acquired.mp p
    exact Except.ok.inj (h t v q _ r)
  rintro h t p q ⟨a,b⟩ r
  cases a with
  | error => rfl
  | ok x => exact congrArg Except.ok (h x (acquired.mpr ⟨t,p,b,r⟩) q)

#print axioms acquired
#print axioms law
end Support
end Cache
