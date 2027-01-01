import DuelReach
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

open Leaves

def mismatch (T U : Table) (ids : Word) : Option (Nat × Nat) :=
  ids.findSome? fun x => (ids.find? fun y => (T x y).isSome != (U x y).isSome).map (x,·)

theorem detected (h : Valid H I T) (g : Valid G I U)
    (sources : ∀ z, z ∈ ids ↔ I z) (r : Bound I H B) (s : Bound I G B)
    (e : mismatch T U ids = some (x,y)) : ReachWitness I B H G x y := by
  obtain ⟨l,a,k,eq,t,_⟩ := List.findSome?_eq_some_iff.mp e
  obtain ⟨b,f,z⟩ := Option.map_eq_some_iff.mp t
  cases z
  have ix := (sources x).mp (by rw [eq];simp)
  have iy := (sources y).mp (List.mem_of_find?_eq_some f)
  have q := List.find?_some f
  apply exposeReach r s ix iy
  rw [← h.reached x ix y,← g.reached x ix y,← Bool.eq_iff_iff]
  exact bne_iff_ne.mp q

theorem reached (h : Valid H I T) (g : Valid G I U)
    (sources : ∀ z, z ∈ ids ↔ I z) :
    mismatch T U ids = none ↔ ReachEq I H G := by
  simp only [mismatch,List.findSome?_eq_none_iff,Option.map_eq_none_iff,List.find?_eq_none,
    sources,bne_iff_ne]
  constructor
  · intro t x y ix iy
    rw [← h.reached x ix y,← g.reached x ix y,Classical.byContradiction (t x ix y iy)]
  intro t x ix y iy
  intro neg
  exact neg <| Bool.eq_iff_iff.mpr ((h.reached x ix y).trans ((t x y ix iy).trans (g.reached x ix y).symm))

inductive Counter where
  | reach (x y : Nat)
  | fromLeft (e : Example)
  | fromRight (e : Example)
  deriving Repr

def diagnose (T U : Table) (ids left right : Word) : Option Counter :=
  match mismatch T U ids with
  | some (x,y) => some (.reach x y)
  | none =>
    match first T U ids left right with
    | some (i,w) => some (.fromLeft (build T i w))
    | none => (first U T ids right left).map fun (j,w) => .fromRight (build U j w)

def Correct (I : Nat → Prop) (B : Nat) (H G : Row) : Counter → Prop
  | .reach x y => ReachWitness I B H G x y
  | .fromLeft e => Distinguishes I B H G e
  | .fromRight e => Distinguishes I B G H e

theorem diagnoseLaw (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids left) (b : Listed I G ids right)
    (r : Bound I H B) (s : Bound I G B) :
    diagnose T U ids left right = none ↔ Substitutable I H G := by
  rw [history r s,← reached h g a.sources,← pureTest h g a b]
  simp only [diagnose,sameCost,Bool.and_eq_true,Option.isNone_iff_eq_none]
  split <;> simp_all
  split <;> simp_all

theorem certified (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids left) (b : Listed I G ids right)
    (r : Bound I H B) (s : Bound I G B) {c : Counter}
    (e : diagnose T U ids left right = some c) : Correct I B H G c := by
  unfold diagnose at e
  split at e
  · rename_i x y z
    cases e
    exact detected h g a.sources r s z
  split at e
  · rename_i i w z
    cases e
    obtain ⟨o,p⟩ := found h g a b z
    exact exhibit h r s o p
  obtain ⟨⟨j,w⟩,z,rfl⟩ := Option.map_eq_some_iff.mp e
  obtain ⟨o,p⟩ := found g h b a z
  exact exhibit g s r o p

#print axioms diagnoseLaw
#print axioms certified
end Duel
end Envelope
