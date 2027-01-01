import BeliefAction
namespace Cache
namespace Belief
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {d n : Nat} {k : K} {r s : List (Event K E)} {q : List (Event X E)}
  {L : List (Event X E) → Prop} {u : Strategy K E}

def Capacity (L : List (Event X E) → Prop) (f : X → K) (d : Nat) (dst : Cap K) :=
  ∀ q t, L (q++t) → Fits dst (atCut d f (reserve L f d) q t)

theorem sufficient (a : Feasible src L) (b : Capacity L f d dst) :
    Serves L f d dst (reserve L f d) := by
  refine ⟨?_,b,?_⟩
  · intro r _
    simp [atCut,reserve,used,pack]
  intro p e t v
  constructor
  · obtain ⟨x,h⟩ := e
    cases h with
    | false => cases x <;> exact True.intro
    | true =>
      cases x with
      | error =>
        obtain ⟨_,_,z⟩ := Residence.cut (by simp [Fits]) (a _ v)
        cases z with
        | step h _ _ _ => cases h
      | ok x =>
        apply (Belief.mem a).mpr
        exact ⟨_,⟨_,v,List.map_append⟩,rfl,Or.inl ⟨rfl,rfl⟩⟩
  intro y h
  unfold atCut at h
  rw [List.map_append,List.map_singleton] at h
  rcases back ((Belief.mem a).mp h) with w|w
  · left
    unfold atCut
    rw [List.map_cons]
    exact (Belief.mem a).mpr w
  exact .inr w

theorem law (a : Feasible src L) :
    (∃ u, Serves L f d dst u) ↔ Capacity L f d dst := by
  refine ⟨?_,fun b => ⟨_,Belief.sufficient a b⟩⟩
  rintro ⟨u,b⟩ p t v
  exact shrink (b.2.1 _ _ v) (distinct ..) (mandatory a b)

def language (src : Cap X) (n : Nat) (t : List (Event X E)) :=
  t.length≤n ∧ Plan src [] t

theorem window :
    ExistsRule n d E src dst f ↔ Capacity (E:=E) (language src n) f d dst := by
  rw [← Belief.law (src:=src) (fun _ h => h.2)]
  simp only [ExistsRule,Correct,Serves,language,List.length_append,List.length_cons,and_imp]

#print axioms sufficient
#print axioms law
#print axioms window
end Belief
end Cache
