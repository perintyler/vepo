import CutDense
import Trace
namespace CutModel
namespace Residue

abbrev Observer := Trace.Observer Nat Bool Bool Bool

def Restricted (I : Nat → Prop) (m : Observer) :=
  ∀ x, ∀ i∈Trace.reads x m, I i

def Record (T : Family) (m : Observer) (l : List Bool) :=
  ∃ x, T x ∧ Trace.log x m=l

def Traces (I : Nat → Prop) (T U : Family) :=
  ∀ m, Restricted I m → ∀ l, Record T m l ↔ Record U m l

variable {T U : Family} {I : Nat → Prop} {m : Observer} {l : List Bool}

theorem transfer (a : Small U) (k : PairKey I T U) (r : Restricted I m)
    (t : Record T m l) : Record U m l := by
  obtain ⟨x,p,rfl⟩ := t
  let ds := (Trace.reads x m).map fun i => (i,x i)
  have pin (i b) (h : gave ds i b) : I i ∧ x i=b := by
    obtain ⟨j,u,w⟩ := List.mem_map.mp h
    cases w
    exact ⟨r _ _ u,rfl⟩
  have g : Compatible U (gave ds) := by
    intro i u j v e b
    exact (k _ _ _ _ (pin i u e).1 (pin j v b).1).mp ⟨x,p,(pin i u e).2,(pin j v b).2⟩
  obtain ⟨y,q,z⟩ := a ds g
  exact ⟨y,q,(Trace.replay (m:=m) (x:=x) (y:=y) (fun i h => (z i (x i) (List.mem_map_of_mem h)).symm)).symm⟩

def probePair (i j : Nat) : Observer :=
  .ask i id fun _ => .ask j id fun _ => .done true

theorem traceKey (a : Small T) (b : Small U) : Traces I T U ↔ PairKey I T U := by
  constructor
  · intro h i u j v p q
    have z := h (probePair i j) (by simp [Restricted,probePair,Trace.reads,p,q]) [u,v]
    simpa [Record,Possible,probePair,Trace.log] using z
  intro k m r l
  exact ⟨transfer b k r,transfer a (fun i u j v p q => (k i u j v p q).symm) r⟩

theorem traceCut {f g : Energy} (a : Switchable f) (b : Switchable g) :
    Traces I (Best f) (Best g) ↔ PairKey I (Best f) (Best g) :=
  traceKey (fun _ p => ((localBest a) _).mpr p) (fun _ p => ((localBest b) _).mpr p)

#print axioms traceCut
end Residue
end CutModel
