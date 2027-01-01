import CompileGraph
namespace Cache
namespace Compile
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable [DecidableEq K] [DecidableEq O]

def test (ts : List (List (Event X E))) (g : Label X E O) (f : X → K) (dst : Cap K) :=
  Holding.check (graph ts g f) (initial ts g) dst

def policy (ts : List (List (Event X E))) (g : Label X E O) (f : X → K) :=
  holding (table (graph ts g f))

variable {g : Label X E O} {ts : List (List (Event X E))}

theorem law :
    test ts g f dst=true ↔ ∃ u, Follows (corpus ts) g f dst u := by
  rw [test,Holding.law,edges,starts,Obligation.extend]

theorem witness (h : test ts g f dst=true) :
    Follows (corpus ts) g f dst (policy ts g f) := by
  have m := Holding.witness h
  rw [edges,starts] at m
  exact ⟨fun _ v => m.1 _ ⟨_,v,rfl⟩,fun _ _ _ => m.2.1 _,
    fun q e t v => m.2.2 _ _ _ ⟨q,e,t,v,rfl,rfl,rfl⟩⟩

theorem minimal {u : O → List K} (a : Follows (corpus ts) g f dst u) (s : O) :
    policy ts g f s ⊆ u s := by
  intro k h
  have m := Holding.membership.mp h
  rw [edges] at m
  clear h
  induction m with
  | hit r =>
    obtain ⟨q,e,t,v,rfl,w,rfl⟩ := r
    have b := (a.2.2 q e t v).1
    rw [w] at b
    exact b
  | back r n _ ih =>
    obtain ⟨q,e,t,v,rfl,rfl,rfl⟩ := r
    exact ((a.2.2 q e t v).2 _ ih).resolve_right n

#print axioms law
#print axioms witness
#print axioms minimal
end Compile
end Cache
