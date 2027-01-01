import RecodeLaw
namespace Cache
namespace Recode
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {L : List (Event X E) → Prop} {g : Label X E O}
  {r : X → J} {s : O} {k : K} {j : J} {c : Cap J} {x : X}
variable {U : Type} {h : Label X E U}

theorem across (a : Faithful L f r) (p : Preserves L f g h) : Preserves L r g h := by
  intro d u
  obtain ⟨w,n,b,z⟩ := mirror a.1 d
  have e : Faithful L r f := ⟨a.2,a.1⟩
  exact (Recode.law e n b z).mpr (p w ((Recode.law e n b z).mp u))

theorem invariant (a : Faithful L f r) : Preserves L f g h ↔ Preserves L r g h :=
  ⟨across a,across ⟨a.2,a.1⟩⟩

theorem finite [DecidableEq O] [DecidableEq U] [DecidableEq J]
    {ts : List (List (Event X E))} (a : Faithful (corpus ts) f r) :
    Preserves (corpus ts) f g h ↔ compareLabels ts r g h 1 (fun _ => 0) (fun _ => 1)=true :=
  (invariant a).trans BudgetCompare.binary.symm

#print axioms across
#print axioms invariant
#print axioms finite
end Recode
end Cache
