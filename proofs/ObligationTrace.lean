import ObligationViews
namespace Cache
namespace Obligation
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {L : List (Event X E) → Prop} {g : Label X E O} {d : Nat}

def Test (L : List (Event X E) → Prop) (g : Label X E O) (f : X → K) (dst : Cap K) :=
  Clean (Edges L g f) ∧ Cold (Edges L g f) (Init L g) ∧ Space (Edges L g f) dst

theorem criterion : (∃ u, Follows L g f dst u) ↔ Test L g f dst := by
  rw [Obligation.extend,Obligation.law]
  rfl

theorem arbitrary : (∃ u, Serves L f d dst u) ↔ Test L (observe f d) f dst := by
  rw [← criterion]
  exact ⟨fun ⟨u,h⟩ => ⟨fun s => u s.1 s.2,h⟩,
    fun ⟨u,h⟩ => ⟨fun q t => u (q,t),h⟩⟩

theorem equivalent (a : Feasible src L) :
    Test L (observe f d) f dst ↔ Belief.Capacity L f d dst :=
  arbitrary.symm.trans (Belief.law a)

#print axioms criterion
#print axioms arbitrary
#print axioms equivalent
end Obligation
end Cache
