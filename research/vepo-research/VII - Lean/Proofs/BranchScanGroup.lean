import BranchScan
namespace Envelope
namespace HistoryBranchTest
open HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def side (s : Pattern n) (b : Bool) := (List.finRange n).filter (fun i => s i==b)

def depth (qs : List (Fin n)) (b : Bool) := if b then qs.length else 1

def queries (s : Pattern n) (b : Bool) :=
  let l := side s b
  if l=[] then [] else [scan l (depth l b)]

theorem fullSide (l : List (Fin n)) (t : Pattern n) :
    ¬(l.filter t).length<l.length ↔ ∀ i∈l, t i=true := by
  have a := List.length_filter_le t l
  rw [show (¬(l.filter t).length<l.length) ↔ (l.filter t).length=l.length by omega]
  simp [List.length_filter_eq_length_iff]

theorem emptySide (l : List (Fin n)) (t : Pattern n) :
    (l.filter t).length<1 ↔ ∀ i∈l, t i=false := by
  rw [Nat.lt_one_iff,List.length_eq_zero_iff]
  simp

theorem group (s t : Pattern n) (b : Bool) :
    (∀ w∈queries s b, HistoryBranchRaw.raw s w=HistoryBranchRaw.raw t w) ↔
    ∀ i, s i=b → t i=b := by
  have e (u : Pattern n) : (∀ i∈side s b, u i=b) ↔ (∀ i, s i=b → u i=b) := by
    simp [side]
  rw [← e t]
  by_cases p : side s b=[]
  · simp [queries,p]
  simp only [queries,p,↓reduceIte,List.mem_singleton,forall_eq]
  have d : depth (side s b) b≠0 := by
    cases b <;> simp [depth,p]
  rw [HistoryBranchRaw.law s t (permitted _ _),threshold s p d,threshold t p d]
  have h := (e s).mpr (fun _ a => a)
  cases b
  · simp only [depth,Bool.false_eq_true,↓reduceIte,emptySide]
    exact iff_true_left h
  simp only [depth,↓reduceIte]
  rw [← fullSide] at h ⊢
  simp [h]

theorem safe (s : Pattern n) (b : Bool) : LegalList n (queries s b) := by
  intro w m
  simp only [queries] at m
  split at m
  · cases m
  obtain rfl := List.mem_singleton.mp m
  exact permitted _ _

#print axioms fullSide
#print axioms emptySide
#print axioms group
#print axioms safe
end HistoryBranchTest
end Envelope
