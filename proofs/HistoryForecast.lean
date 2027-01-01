import ExtraKey
import Transfer
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}

open Joint Cache
variable {Q D Err M A : Type} {I : Nat → Prop} {B : Nat}

theorem decoder (fallback : G) (xs : List X) (f : X → K) (g : X → G) (b : Nat) :
    occupancy (xs.map (pair f g)) (b+2)=occupancy (xs.map f) (b+2) ↔
    ∃ d : K → G, ∀ x∈xs, d (f x)=g x := by
  classical
  rw [unchanged]
  constructor
  · intro p
    let use (k : K) := ∃ x∈xs, f x=k
    let d (k : K) := if h : use k then g (Classical.choose h) else fallback
    refine ⟨d,fun x l => ?_⟩
    have m : use (f x) := ⟨x,l,rfl⟩
    simp only [d,m,↓reduceDIte]
    obtain ⟨a,c⟩ := Classical.choose_spec m
    exact p _ a _ l c
  · rintro ⟨d,u⟩ x m y n t
    rw [← u x m,← u y n,t]

abbrev InPool (xs : List X) := {x : X // x∈xs}
def restrict (xs : List X) (f : X → K) (x : InPool xs) := f x.val

theorem policy (obs : X → Q → A) (fallback : Q → A)
    {b : Nat} (z : occupancy (xs.map (pair f obs)) (b+2)=occupancy (xs.map f) (b+2))
    {src : Cap (InPool xs)} {dst : Cap K}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ x, dst.weight (restrict xs f x) ≤ src.weight x) :
    ∃ d : K → Q → A, ∀ (input : List (Except Err (InPool xs))) (reward : Nat → Nat)
      (amount : Nat) (ask : M → Q) (update : M → Except Err A → M) (m : M),
      (Earns src input reward amount → Earns dst (input.map (raw (restrict xs f))) reward amount) ∧
      interact d ask update m (input.map (raw (restrict xs f))) =
        interact (restrict xs obs) ask update m input := by
  obtain ⟨d,h⟩ := (decoder fallback _ _ _ _).mp z
  exact ⟨d,fun input reward amount ask update m =>
    ⟨earnings _ slots bytes size,adaptive _ d (fun x q => congrFun (h x.val x.property) q)
      ask update m input⟩⟩

variable (p : Contract I B X Q D) (pop : List (History I B))

theorem status (b : Nat) :
    occupancy (pop.map (pair signature (code p))) (b+2)=
      occupancy (pop.map signature) (b+2) ↔
    ∀ a∈pop, ∀ c∈pop, Envelope.Substitutable I a.row c.row → p.status a=p.status c := by
  rw [unchanged]
  constructor
  · exact fun h a i c j t => congrArg Prod.fst (h a i c j ((historyKey a c).mpr t))
  · exact fun h a i c j t => Joint.factor p a c t (h a i c j ((historyKey a c).mp t))

theorem completeHistory (b : Nat) :
    occupancy (pop.map (pair (code p) signature)) (b+2)=
      occupancy (pop.map (code p)) (b+2) ↔
    ∀ a∈pop, ∀ c∈pop, Vepo.Agree (observe p) a c → Envelope.Substitutable I a.row c.row := by
  rw [unchanged]
  simp only [Safe,minimalCode,← historyKey]

theorem extension (extra : History I B → G) (b : Nat) :
    occupancy (pop.map (pair (code p) extra)) (b+2)=occupancy (pop.map (code p)) (b+2) ↔
    ∀ a∈pop, ∀ c∈pop, Vepo.Agree (observe p) a c → extra a=extra c := by
  rw [unchanged]
  simp only [Safe,minimalCode]

#print axioms policy
#print axioms status
#print axioms completeHistory
#print axioms extension
end Refinement
