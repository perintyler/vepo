import SuffixOffset
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {A : Type} [DecidableEq A]

structure Site where
  i : Nat
  off : Word
  on : Word
  deriving DecidableEq, Repr

def Site.word (s : Site) (a : Bool) := if a then s.on else s.off

def render (ss : List Site) (x : Bits) : Word :=
  ss.flatMap (fun s => s.word (x s.i))

abbrev Memory := List (Nat × Bool)

def trace (before : List Nat) (ss : List Site) (x : Bits) : Memory :=
  ((ss.map Site.i).filter (fun k => decide (k∈before))).map (fun k => (k,x k))

def keep (before : List Nat) (m : Memory) :=
  m.filter (fun p => decide (p.1∈before))

theorem keepLaw (i : Nat) (before : List Nat) (ss : List Site) (x : Bits) :
    keep before (trace (i::before) ss x)=trace before ss x := by
  simp only [keep,trace,List.filter_map,Function.comp_def,List.filter_filter]
  congr 2
  apply List.filter_congr
  intro k _
  simp
  grind

theorem traceStep (s : Site) (before : List Nat) (ss : List Site) (x : Bits) :
    keep before ((s.i,x s.i)::trace (s.i::before) ss x)=trace before (s::ss) x := by
  have e := keepLaw s.i before ss x
  unfold keep at e ⊢
  rw [List.filter_cons,e]
  simp only [trace,List.map_cons,List.filter_cons]
  split <;> simp

def consistent (i : Nat) (b : Bool) (m : Memory) :=
  m.all fun p => decide (p.1=i → p.2=b)

theorem traceLaw (i : Nat) (before : List Nat) (ss : List Site) (x : Bits) (b : Bool) :
    consistent i b (trace (i::before) ss x)=true ↔ (i∈ss.map Site.i → x i=b) := by
  rw [consistent,List.all_eq_true]
  constructor
  · intro h m
    exact (decide_eq_true_eq.mp (h (i,x i) (List.mem_map.mpr
      ⟨i,List.mem_filter.mpr ⟨m,by simp⟩,rfl⟩))) rfl
  intro h p m
  obtain ⟨k,u,rfl⟩ := List.mem_map.mp m
  apply decide_eq_true
  intro e
  change k=i at e
  subst k
  exact h (List.mem_filter.mp u).1

#print axioms traceLaw
end Residual
end Alignment
end CutModel
