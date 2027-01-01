import BranchRawOpt
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

noncomputable def answer (s : Pattern n) (w : Word) :=
  (maxima (graphOf s) w, HistoryBranchRaw.raw s w, outcome (complement s) w)

theorem agrees (s t : Pattern n) (w : Word) :
    answer s w=answer t w ↔ Same (graphOf s) (graphOf t) w := by
  simp only [answer,Prod.mk.injEq,Same,HistoryBranchRaw.raw,outcome,graphOf,funext_iff,eq_iff_iff]

theorem pair (s t : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) :
    answer s w=answer t w ↔
    (HistoryBranchRaw.test s w ↔ HistoryBranchRaw.test t w) ∧
      clean s (extract n w)=clean t (extract n w) := by
  have e : maxima (graphOf s) w=maxima (graphOf t) w :=
    HistoryBranchClass.unchanged _ _ o
  simp only [answer,Prod.mk.injEq,e,true_and,HistoryBranchRaw.law s t o,
    HistoryBranchClass.law s t o]

theorem reuse {m : Nat} (p : Cert HistoryBranchRaw.raw s m) : Cert answer s m := by
  obtain ⟨ws,l,h,b⟩ := p
  refine ⟨ws,l,fun t a => h t (fun v z => ?_),b⟩
  exact congrArg (fun x => x.2.1) (a v z)

def Single (s : Pattern n) := ∃ i, ∀ j, s j=true ↔ j=i

theorem allRead (o : Over (HistoryBranchClass.allowed n) w) (h : Identifies answer s [w])
    (i : Fin n) : extract n w i=true := by
  by_cases p : extract n w i=true
  · exact p
  have m : answer s w=answer (toggled s i) w := by
    apply (pair _ _ o).mpr
    refine ⟨?_,(sameElsewhere (Bool.eq_false_iff.mpr p)).symm⟩
    by_cases a : Active n w
    · have e : cost s w=cost (toggled s i) w := by
        apply localCost
        intro j u
        have d : j≠i := by
          intro e
          subst j
          exact p (by simp [extract,a.1,u])
        simp [toggled,d]
      rw [strict _ a,strict _ a,e]
    simp [HistoryBranchRaw.test,a]
  have z := congrFun (h (toggled s i) (by simpa using m)) i
  simp [toggled] at z

#print axioms agrees
#print axioms pair
#print axioms reuse
#print axioms allRead
end HistoryBranchJoint
end Envelope
