import JointBit
namespace Envelope
namespace DirectSum
open Transcript
variable {X D α β : Type} [DecidableEq X] {m k : Nat} {x y : X}

abbrev Request (X : Type) := X × Pool.Q
abbrev Reply := Target.Result

noncomputable def oracle (m : Nat) (world : X → Nat) (q : Request X) : Reply :=
  Target.observe m (world q.1) q.2

def solo (x : X) (a : Nat) := fun y => if x=y then a else 0

noncomputable def restrict (m : Nat) (x : X) : Tree (Request X) Reply β → Tree Pool.Q Reply β
  | .stop b => .stop b
  | .ask (y,q) next =>
    if x=y then .ask q (fun r => restrict m x (next r))
    else restrict m x (next (Target.observe m 0 q))

theorem fixedOthers (t : Tree (Request X) Reply β) (m a : Nat) (x : X) :
    readout (Target.observe m a) (restrict m x t) = readout (oracle m (solo x a)) t ∧
    (trace (Target.observe m a) (restrict m x t)).length =
      ((trace (oracle m (solo x a)) t).map Prod.fst).count x := by
  induction t with
  | stop => simp [restrict,trace,readout]
  | ask q next ih =>
    obtain ⟨y,q⟩ := q
    by_cases e : x=y
    · subst y
      have z := ih (Target.observe m a q)
      simp only [restrict,ite_true,eq_self,readout,trace,List.map_cons,List.count_cons,
        List.length_cons,oracle,solo] at *
      simpa using z
    have z := ih (Target.observe m 0 q)
    simp only [restrict,ite_eq_right e,readout,trace,List.map_cons,List.count_cons,
      oracle,solo] at *
    simpa [Ne.symm e] using z

theorem countSum (ys : List X) (x : X) (xs : List X) :
    (xs.map (fun i => (x::ys).count i)).sum =
    (xs.map (fun i => ys.count i)).sum + xs.count x := by
  induction xs with
  | nil => simp
  | cons t xs ih =>
    rw [List.map_cons,List.map_cons,List.sum_cons,List.sum_cons,ih,List.count_cons,List.count_cons]
    simp only [beq_iff_eq];grind

theorem disjoint (xs ys : List X) (d : xs.Nodup) :
    (xs.map (fun i => ys.count i)).sum ≤ ys.length := by
  induction ys with
  | nil => clear d;induction xs <;> simp_all
  | cons y ys ih =>
    rw [countSum,d.count,List.length_cons]
    split <;> omega

#print axioms fixedOthers
#print axioms disjoint
end DirectSum
end Envelope
