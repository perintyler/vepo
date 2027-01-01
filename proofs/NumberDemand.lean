import CorpusSurrogate
namespace Cache
namespace Numbering
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {ts : List (List (Event X E))} {eq : X → X → Bool}
  {x y : X} {r : X → J}

def hits (ts : List (List (Event X E))) :=
  ts.flatMap (fun t => t.filterMap (fun e => if e.2 then e.1.toOption else none))

theorem hit : x∈hits ts ↔ Demand (corpus ts) x := by
  simp only [hits,List.mem_flatMap,List.mem_filterMap]
  constructor
  · rintro ⟨t,p,⟨v,b⟩,m,h⟩
    cases b with
    | false => cases h
    | true =>
      cases v with
      | error => cases h
      | ok z =>
        change some z=some x at h
        cases h
        obtain ⟨q,u,rfl⟩ := List.mem_iff_append.mp m
        exact ⟨_,_,p⟩
  rintro ⟨q,t,p⟩
  exact ⟨_,p,(.ok x,true),by simp,rfl⟩

theorem got : x∈entries ts ↔ Acquired (corpus ts) x := by
  rw [acquired]
  constructor
  · rintro ⟨t,p,b,m⟩
    obtain ⟨q,u,rfl⟩ := List.mem_iff_append.mp m
    exact ⟨_,_,_,p⟩
  rintro ⟨q,b,t,p⟩
  exact ⟨_,p,b,by simp⟩

theorem included : hits ts ⊆ entries ts :=
  fun _ h => got.mpr (success (hit.mp h))

def Exact (ts : List (List (Event X E))) (f : X → K) (eq : X → X → Bool) :=
  ∀ x∈hits ts, ∀ y∈entries ts, eq x y=true ↔ f y=f x

def number (ts : List (List (Event X E))) (eq : X → X → Bool) (y : X) :=
  (hits ts).findIdx (fun x => eq x y)

theorem sameIndex {u v : X → Bool} (h : ∀ x∈l, u x=v x) :
    l.findIdx u=l.findIdx v := by
  induction l with
  | nil => rfl
  | cons x l ih =>
    rw [List.findIdx_cons,List.findIdx_cons,h x (by simp),ih (fun _ y => h _ (.tail _ y))]

#print axioms hit
#print axioms got
#print axioms included
#print axioms sameIndex
end Numbering
end Cache
