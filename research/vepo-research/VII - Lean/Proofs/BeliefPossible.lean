import PreviewLaw
namespace Cache
namespace Belief
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {d n : Nat} {k : K} {r s : List (Event K E)} {q : List (Event X E)}
  {L : List (Event X E) → Prop} {u : Strategy K E}

def Possible (L : List (Event X E) → Prop) (f : X → K) (d : Nat)
    (r s : List (Event K E)) (k : K) :=
  ∃ t, (∃ h, L h ∧ h.map (Cache.encode f)=r++t) ∧ t.take d=s ∧ Need k t

open Classical in
noncomputable def reserve (L : List (Event X E) → Prop) (f : X → K) (d : Nat) :
    Strategy K E :=
  fun r s => pack id ((used r).filter (fun k => decide (Possible L f d r s k)))

def Feasible (src : Cap X) (L : List (Event X E) → Prop) :=
  ∀ t, L t → Plan src [] t

theorem split {r s : List (Event K E)} (b : t.map (Cache.encode f)=r++s) :
    ∃ p q, t=p++q ∧ p.map (Cache.encode f)=r ∧ q.map (Cache.encode f)=s := by
  refine ⟨t.take r.length,t.drop r.length,(List.take_append_drop ..).symm,?_,?_⟩
  · rw [List.map_take,b,List.take_left]
  rw [List.map_drop,b,List.drop_left]

theorem mem (a : Feasible src L) :
    k∈reserve L f d r s ↔ Possible L f d r s k := by
  simp [reserve,Cache.mem]
  rintro ⟨t,⟨h,b,w⟩,_,v⟩
  obtain ⟨p,q,rfl,rfl,rfl⟩ := Belief.split w
  exact (seen (a _ b) v).1

#print axioms split
#print axioms mem
end Belief
end Cache
