import HoldingDepth
namespace Cache
namespace Holding
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable [DecidableEq O] [DecidableEq K] {g : List (Arc O K E)} {k : K} {s : O} {i : Nat}

def table (g : List (Arc O K E)) : List (K × List O) :=
  (keys g).map (fun k => (k,stage g k (sources g).length))

def holding (w : List (K × List O)) (s : O) :=
  distinctList ((w.filter fun p => decide (s∈p.2)).map Prod.fst)

omit [DecidableEq O] in
theorem keyMem (h : Forced (relation g) s k) : k∈keys g := by
  induction h with
  | hit m => exact members.mpr (List.mem_filterMap.mpr ⟨_,m,rfl⟩)
  | back _ _ _ ih => exact ih

theorem membership : k∈holding (table g) s ↔ Forced (relation g) s k := by
  simp only [holding,members,List.mem_map,List.mem_filter,table,decide_eq_true_eq]
  constructor
  · rintro ⟨_,⟨⟨x,_,rfl⟩,w⟩,z⟩
    subst k
    exact sound w
  intro h
  exact ⟨_,⟨⟨_,keyMem h,rfl⟩,complete h⟩,rfl⟩

def fitsTest (dst : Cap K) (l : List K) :=
  decide (l.length≤dst.entries ∧ (l.map dst.weight).sum≤dst.bytes)

theorem testLaw (w : List (K × List O)) :
    fitsTest dst (holding w s)=true ↔ Fits dst (holding w s) := by
  rw [fitsTest,decide_eq_true_eq,Fits]
  exact ⟨fun v => ⟨Holding.unique _,v⟩,fun v => v.2⟩

def cleanTest (a : Arc O K E) : Bool :=
  match a.event with
  | (.error _,true) => false
  | _ => true

omit [DecidableEq O] [DecidableEq K] in
theorem good : g.all cleanTest=true ↔ Clean (relation g) := by
  rw [List.all_eq_true]
  constructor
  · intro a s d t v
    have e := a _ v
    cases e
  intro h a m
  obtain ⟨s,⟨z,b⟩,t⟩ := a
  cases z <;> cases b <;> try rfl
  exact False.elim (h _ _ _ m)

#print axioms keyMem
#print axioms membership
#print axioms testLaw
#print axioms good
end Holding
end Cache
