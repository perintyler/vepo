import HoldingBuild
namespace Cache
namespace Holding
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable [DecidableEq O] [DecidableEq K] {g : List (Arc O K E)} {k : K} {s : O} {i : Nat}

def check (g : List (Arc O K E)) (starts : List O) (dst : Cap K) :=
  let w := table g
  g.all cleanTest && starts.all (fun s => (holding w s).isEmpty) &&
    (sources g).all (fun s => fitsTest dst (holding w s))

variable {starts : List O}

theorem equalCold :
    starts.all (fun s => (holding (table g) s).isEmpty)=true ↔
      Cold (relation g) (fun s => s∈starts) := by
  simp only [List.all_eq_true,List.isEmpty_iff,List.eq_nil_iff_forall_not_mem,membership]
  rfl

theorem equalSpace :
    (sources g).all (fun s => fitsTest dst (holding (table g) s))=true ↔
      Space (relation g) dst := by
  simp only [List.all_eq_true,testLaw]
  constructor
  · intro a s
    by_cases b : s∈sources g
    · exact ⟨_,a s b,fun _ => membership.mpr⟩
    exact ⟨[],by simp [Fits],fun _ h => False.elim (b (sub (complete h)))⟩
  intro v s _
  obtain ⟨p,u,w⟩ := v s
  exact shrink u (Holding.unique _) (fun _ m => w _ (membership.mp m))

theorem law :
    Holding.check g starts dst=true ↔
    ∃ u, Implements (relation g) (fun s => s∈starts) dst u := by
  simp only [Holding.check,Bool.and_eq_true,good,equalCold,equalSpace,Obligation.law,and_assoc]

theorem witness (h : Holding.check g starts dst=true) :
    Implements (relation g) (fun s => s∈starts) dst (holding (table g)) := by
  obtain ⟨a,b,c⟩ := Obligation.law.mp (Holding.law.mp h)
  refine ⟨fun s v => List.eq_nil_iff_forall_not_mem.mpr
    (fun k m => b s v k (membership.mp m)),?_,?_⟩
  · intro s
    obtain ⟨p,u,w⟩ := c s
    exact shrink u (Holding.unique _) (fun _ m => w _ (membership.mp m))
  intro s e t r
  constructor
  · obtain ⟨x,j⟩ := e
    cases j with
    | false => cases x <;> exact True.intro
    | true =>
      cases x with
      | error d => exact False.elim (a s d t r)
      | ok k => exact membership.mpr (.hit r)
  intro k v
  by_cases w : e.1=.ok k
  · exact .inr w
  exact .inl (membership.mpr (.back r w (membership.mp v)))

#print axioms equalCold
#print axioms equalSpace
#print axioms law
#print axioms witness
end Holding
end Cache
