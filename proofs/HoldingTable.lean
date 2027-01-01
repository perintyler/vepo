import ObligationPanel
namespace Cache
namespace Holding
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def distinctList [DecidableEq X] : List X → List X
  | [] => []
  | x::xs =>
    let t := distinctList xs
    if x∈t then t else x::t

theorem members [DecidableEq X] {x : X} : x∈distinctList l ↔ x∈l := by
  induction l with
  | nil => simp [distinctList]
  | cons y l ih =>
    simp only [distinctList]
    split
    · next a =>
      simp only [List.mem_cons,ih]
      exact ⟨Or.inr,fun h => h.elim (fun e => ih.mp (e.symm ▸ a)) id⟩
    simp [ih]

theorem unique [DecidableEq X] (l : List X) : (distinctList l).Nodup := by
  induction l with
  | nil => simp [distinctList]
  | cons x l ih =>
    simp only [distinctList]
    split
    · exact ih
    next h => exact List.nodup_cons.mpr ⟨h,ih⟩

structure Arc (O K E : Type) where
  source : O
  event : Event K E
  target : O

def relation (g : List (Arc O K E)) : Moves O K E :=
  fun s a t => Arc.mk s a t ∈ g

def sources [DecidableEq O] (g : List (Arc O K E)) :=
  distinctList (g.map Arc.source)

def keys [DecidableEq K] (g : List (Arc O K E)) :=
  distinctList (g.filterMap (fun a => a.event.1.toOption))

variable [DecidableEq O] [DecidableEq K] {g : List (Arc O K E)} {k : K} {s : O} {i : Nat}

def mark (k : K) (t : List O) (a : Arc O K E) : Bool :=
  if a.event.1.toOption=some k then a.event.2 else decide (a.target∈t)

def stage (g : List (Arc O K E)) (k : K) : Nat → List O
  | 0 => []
  | n+1 =>
    let t := stage g k n
    (sources g).filter fun s =>
      decide (s∈t) || g.any (fun a => decide (a.source=s) && mark k t a)

theorem markLaw {a : Arc O K E} {t : List O} :
    mark k t a=true ↔ (a.event=(.ok k,true) ∨ (a.event.1≠.ok k ∧ a.target∈t)) := by
  obtain ⟨s,⟨v,b⟩,u⟩ := a
  cases v with
  | error => simp [mark,Except.toOption]
  | ok x =>
    by_cases e : x=k <;> simp [mark,Except.toOption,e]

#print axioms members
#print axioms unique
#print axioms markLaw
end Holding
end Cache
