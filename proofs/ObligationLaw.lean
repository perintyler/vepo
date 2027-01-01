import ObligationGraph
namespace Cache
namespace Obligation
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {R : Moves O K E} {start : O → Prop} {u : O → List K}
  {s v : O} {k : K} {e : Event K E}

open Classical in
noncomputable def least (b : Space R dst) (s : O) :=
  (Classical.choose (b s)).filter (fun k => decide (Forced R s k))

theorem mem (b : Space R dst) : k∈least b s ↔ Forced R s k := by
  simp [least]
  exact (Classical.choose_spec (b s)).2 _

theorem fits (b : Space R dst) (s : O) : Fits dst (least b s) := by
  have v := (Classical.choose_spec (b s)).1
  exact shrink v (v.1.filter _) (fun _ m => (List.mem_filter.mp m).1)

theorem sufficient (a : Clean R) (c : Cold R start) (b : Space R dst) :
    Implements R start dst (least b) := by
  refine ⟨?_,Obligation.fits b,?_⟩
  · intro s h
    exact List.eq_nil_iff_forall_not_mem.mpr (fun k m => c s h k ((Obligation.mem b).mp m))
  intro s e t r
  constructor
  · obtain ⟨x,j⟩ := e
    cases j with
    | false => cases x <;> exact True.intro
    | true =>
      cases x with
      | error d => exact False.elim (a s d t r)
      | ok k => exact (Obligation.mem b).mpr (.hit r)
  intro k v
  by_cases h : e.1=.ok k
  · exact .inr h
  exact .inl ((Obligation.mem b).mpr (.back r h ((Obligation.mem b).mp v)))

theorem law : (∃ u, Implements R start dst u) ↔ Clean R ∧ Cold R start ∧ Space R dst :=
  ⟨fun ⟨_,a⟩ => Obligation.necessary a,
    fun ⟨a,c,b⟩ => ⟨_,Obligation.sufficient a c b⟩⟩

#print axioms mem
#print axioms fits
#print axioms sufficient
#print axioms law
end Obligation
end Cache
