import CompileLaw
namespace Cache
namespace Compile
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable [DecidableEq K] [DecidableEq E]

local instance : DecidableEq (Except E K) := by
  intro x y
  cases x <;> cases y <;> simp <;> infer_instance

def preview (ts : List (List (Event X E))) (f : X → K) (d : Nat) (dst : Cap K) :=
  test ts (observe f d) f dst

def rule (ts : List (List (Event X E))) (f : X → K) (d : Nat) : Strategy K E :=
  fun q t => policy ts (observe f d) f (q,t)

variable {ts : List (List (Event X E))} {d : Nat}

theorem exactPreview :
    preview ts f d dst=true ↔ ∃ u, Serves (corpus ts) f d dst u := by
  rw [preview,Compile.law,criterion,arbitrary]

theorem serves (h : preview ts f d dst=true) :
    Serves (corpus ts) f d dst (rule ts f d) :=
  Compile.witness (g:=observe f d) h

theorem optimal {u : Strategy K E} (h : Serves (corpus ts) f d dst u)
    (q v : List (Event K E)) : rule ts f d q v ⊆ u q v :=
  minimal (g:=observe f d) (u:=fun s => u s.1 s.2) h (q,v)

#print axioms exactPreview
#print axioms serves
#print axioms optimal
end Compile
end Cache
