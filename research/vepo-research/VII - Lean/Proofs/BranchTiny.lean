import BranchIntervalLocal
namespace Envelope
namespace HistoryBranchLocal
open HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

def countOn (s : Pattern n) (l : List (Fin n)) := (l.filter s).length

theorem emptyScan (s : Pattern n) {d : Nat} (a : d≠0) :
    clean s (extract n (scan qs d))=true ↔ countOn s qs=0 := by
  have h (i : Fin n) : extract n (scan qs d) i=true ↔ i∈qs := by
    simp [extract,contains,a]
    grind
  simp [countOn,zeros,h]

theorem hide (e : countOn s qs=countOn t qs) (p : qs≠[]) {d : Nat} (a : d≠0) :
    answer s (scan qs d)=answer t (scan qs d) := by
  apply (HistoryBranchJoint.pair _ _ (permitted _ _)).mpr
  refine ⟨?_,Bool.eq_iff_iff.mpr ?_⟩
  · rw [HistoryBranchTest.threshold s p a,HistoryBranchTest.threshold t p a]
    exact iff_of_eq (congrArg (fun x => x<d) e)
  rw [emptyScan _ a,emptyScan _ a,e]

def links (i j : Fin n) : List Word :=
  [scan [i,j] 1, scan [i,j] 2]

theorem readCount (c : Channel f) (h : EqualOn f s t (links i j)) :
    countOn s [i,j]=countOn t [i,j] := by
  have h' (d : Nat) (p : d=1 ∨ d=2) :
      countOn s [i,j]<d ↔ countOn t [i,j]<d := by
    have v : scan [i,j] d ∈ links i j := by rcases p with rfl|rfl <;> simp [links]
    have e := (HistoryBranchRaw.law _ _ (permitted _ _)).mp (c.strong _ _ _ (h _ v))
    have a : d≠0 := by omega
    rw [HistoryBranchTest.threshold _ (by simp) a,HistoryBranchTest.threshold _ (by simp) a] at e
    exact e
  have a := h' 1 (.inl rfl)
  have b := h' 2 (.inr rfl)
  have h1 : countOn s [i,j]≤2 := List.length_filter_le _ _
  have h2 : countOn t [i,j]≤2 := List.length_filter_le _ _
  omega

theorem hideCount (c : Channel f) (e : countOn s [i,j]=countOn t [i,j]) :
    EqualOn f s t (links i j) := by
  intro w m
  apply c.weak
  simp only [links,List.mem_cons,List.not_mem_nil,or_false] at m
  rcases m with rfl|rfl <;> exact hide e (by simp) (by decide)

#print axioms emptyScan
#print axioms hide
#print axioms readCount
#print axioms hideCount
end HistoryBranchLocal
end Envelope
