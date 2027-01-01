import BranchLocalExact
namespace Envelope
namespace HistoryBranchMask
open HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

def Trapped (s t u v : Pattern n) :=
  ∀ w, Over (HistoryBranchClass.allowed n) w → answer s w=answer t w →
    HistoryBranchRaw.raw u w=HistoryBranchRaw.raw v w

theorem reverse (p : Trapped s t u v) : Trapped s t v u :=
  fun w o h => (p w o h).symm

theorem guard (p : Trapped s t u v) (a : l≠[]) (b : d≠0)
    (e : countOn s l=0 ↔ countOn t l=0) (z : countOn s l<d ↔ countOn t l<d) :
    countOn u l<d ↔ countOn v l<d := by
  have h : answer s (scan l d)=answer t (scan l d) := by
    apply (HistoryBranchJoint.pair _ _ (permitted _ _)).mpr
    refine ⟨?_,Bool.eq_iff_iff.mpr ?_⟩
    · rw [HistoryBranchTest.threshold _ a b,HistoryBranchTest.threshold _ a b]
      exact z
    rw [emptyScan _ b,emptyScan _ b,e]
  have r := (HistoryBranchRaw.law _ _ (permitted _ _)).mp (p _ (permitted _ _) h)
  rw [HistoryBranchTest.threshold _ a b,HistoryBranchTest.threshold _ a b] at r
  exact r

theorem identical (p : Trapped s t u v) (e : s i=t i) : u i=v i := by
  have q := guard (l:=[i]) (d:=1) p (by simp) (by decide)
    (by cases a : t i <;> simp [countOn,e,a]) (by cases a : t i <;> simp [countOn,e,a])
  cases a : u i <;> cases b : v i <;> simp_all [countOn]

theorem paired (p : Trapped s t u v) (e : countOn s [i,j]=countOn t [i,j]) :
    countOn u [i,j]=countOn v [i,j] :=
  readCount (rawChannel n) fun w m => p _ (by
    simp [links] at m
    rcases m with rfl|rfl <;> exact permitted _ _)
    (hideCount (jointChannel n) e w m)

#print axioms reverse
#print axioms guard
#print axioms identical
#print axioms paired
end HistoryBranchMask
end Envelope
