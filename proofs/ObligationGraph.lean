import BeliefPanel
namespace Cache
namespace Obligation
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

abbrev Moves (O K E : Type) := O → Event K E → O → Prop

inductive Forced (R : Moves O K E) : O → K → Prop
  | hit {s t k} : R s (.ok k,true) t → Forced R s k
  | back {s t k e} : R s e t → e.1≠.ok k → Forced R t k → Forced R s k

def Implements (R : Moves O K E) (start : O → Prop) (dst : Cap K) (u : O → List K) :=
  (∀ s, start s → u s=[]) ∧ (∀ s, Fits dst (u s)) ∧
    ∀ s e t, R s e t → Hit (u s) e ∧ Allowed (u s) e (u t)

def Clean (R : Moves O K E) := ∀ s d t, ¬R s (.error d,true) t

def Cold (R : Moves O K E) (start : O → Prop) := ∀ s, start s → ∀ k, ¬ Forced R s k

def Space (R : Moves O K E) (dst : Cap K) :=
  ∀ s, ∃ p, Fits dst p ∧ ∀ k, Forced R s k → k∈p

variable {R : Moves O K E} {start : O → Prop} {u : O → List K}
  {s v : O} {k : K} {e : Event K E}

theorem must (a : Implements R start dst u) (b : Forced R s k) : k∈u s := by
  induction b with
  | hit r => exact (a.2.2 _ _ _ r).1
  | back r n _ ih => exact ((a.2.2 _ _ _ r).2 _ ih).resolve_right n

theorem necessary (a : Implements R start dst u) :
    Clean R ∧ Cold R start ∧ Space R dst := by
  refine ⟨fun s d t r => (a.2.2 _ _ _ r).1,?_,fun s => ⟨u s,a.2.1 s,fun _ => must a⟩⟩
  intro s b k v
  have := must a v
  rw [a.1 s b] at this
  cases this

#print axioms must
#print axioms necessary
end Obligation
end Cache
