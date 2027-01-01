import BranchEmptyEdge
namespace Envelope
namespace HistoryBranchEdge
open HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

def others (i : Fin n) := (List.finRange n).filter (fun j => j != i)

def skipBit (i : Fin n) := (others i).map pairWord

def rawEdge (i : Fin n) := skipBit i ++ (others i).map (fun j => scan [i,j] 2)

theorem omitSafe (i : Fin n) : LegalList n (skipBit i) := by
  intro w m
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp m
  exact allowedPair j

theorem edgeSafe (i : Fin n) : LegalList n (rawEdge i) := by
  intro w m
  rcases List.mem_append.mp m with p|p
  · exact omitSafe i _ p
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp p
  exact permitted _ _

theorem readOne (c : Channel f) : f s (pairWord j)=f t (pairWord j) ↔ s j=t j := by
  have z : pairWord j=scan [j] 1 := rfl
  rw [z]
  constructor
  · intro h
    have a := (HistoryBranchRaw.law _ _ (permitted _ _)).mp (c.strong _ _ _ h)
    rw [HistoryBranchTest.threshold _ (by simp) (by decide),
      HistoryBranchTest.threshold _ (by simp) (by decide)] at a
    cases p : s j <;> cases q : t j <;> simp_all
  intro e
  apply c.weak
  exact hide (by cases a : t j <;> simp [countOn,e,a]) (by simp) (by decide)

theorem omitLaw (c : Channel f) :
    EqualOn f s t (skipBit i) ↔ ∀ j, j≠i → s j=t j := by
  constructor
  · intro h j d
    exact (readOne c).mp (h _ (List.mem_map.mpr ⟨j,by simp [others,d],rfl⟩))
  intro h w m
  obtain ⟨j,p,rfl⟩ := List.mem_map.mp m
  exact (readOne c).mpr (h j (by simpa [others] using p))

theorem flipOnly (h : ∀ j, j≠i → s j=t j) (d : s≠t) : t=toggled s i := by
  have a : s i≠t i := fun e => d (funext fun j => by
    by_cases b : j=i
    · exact b ▸ e
    exact h j b)
  funext j
  by_cases e : j=i
  · subst j
    cases p : s i <;> cases q : t i <;> simp_all [toggled]
  simp [toggled,e,h j e]

#print axioms omitSafe
#print axioms edgeSafe
#print axioms readOne
#print axioms omitLaw
#print axioms flipOnly
end HistoryBranchEdge
end Envelope
