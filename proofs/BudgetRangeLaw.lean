import BudgetInterval
namespace Cache
namespace BudgetRange
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {lo hi d : K → Nat} {m : Nat}

theorem sufficiency (s : Slots 0 R i T j) (p : Dominance m lo hi R T) :
    Implication m lo hi R i T j := by
  intro d z a
  obtain ⟨u,h⟩ := a
  obtain ⟨clean,cold,cap⟩ := Obligation.law.mp (s _ (free (c:=d) ⟨u,h⟩))
  refine Obligation.law.mpr ⟨clean,cold,?_⟩
  intro t
  have f := Obligation.fits cap t
  refine ⟨least cap t,⟨f.1,f.2.1,?_⟩,fun _ => (Obligation.mem cap).mpr⟩
  by_cases l : m < mass hi (least cap t)
  · obtain ⟨q,v,y,w,e⟩ := p t _ f.1 (fun _ => (Obligation.mem cap).mp) l
    have r := shrink (h.2.1 q) y (fun _ k => must h (w _ k))
    exact Nat.le_trans (every y f.1 e z.2) r.2.2
  exact Nat.le_trans (monotone (fun k _ => (z.2 k).2)) (Nat.le_trans (Nat.le_of_not_lt l) z.1)

theorem endpoints : Implication m lo hi R i T j ↔ Probes m lo hi R i T j := by
  constructor
  · exact fun h c z _ => h c z
  intro h c z a
  exact sufficiency (slots a z h) (necessity a z h) c z a

theorem law :
    Implication m lo hi R i T j ↔
      ((∃ c, Admits m lo hi c ∧ Can R i c) → Slots 0 R i T j ∧ Dominance m lo hi R T) := by
  constructor
  · rintro h ⟨_,z,a⟩
    exact ⟨slots a z (endpoints.mp h),necessity a z (endpoints.mp h)⟩
  intro h c z a
  obtain ⟨s,p⟩ := h ⟨c,z,a⟩
  exact sufficiency s p c z a

#print axioms sufficiency
#print axioms endpoints
#print axioms law
end BudgetRange
end Cache
