import PlanTree
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

open Transcript EmitGraph
variable {t : PlanTree} {q : Ask} {p : Packet}

theorem decode (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (d : xs.Nodup) (u : B≤T) (r : i∈xs)
    (w : depth ids xs≤k-e) :
    Retry.Robust (reply ids B i) i (buildPlan ids B k xs T) e k := by
  induction k generalizing xs T e with
  | zero =>
    have s : xs.length≤1 := (OrderedDepth.zero d (ids:=ids)).mp (by omega)
    exact early s r
  | succ k ih =>
    rw [buildPlan]
    split
    · rename_i s
      exact early s r
    rename_i a
    obtain ⟨q,g⟩ := viable (ids:=ids) d (by omega)
    obtain ⟨f,y⟩ := reduced g
    rw [g]
    have right : reply ids B i (emit (compile ids B q) T)=test q i := by
      rw [reply,check h m l f u (l _ r)]
      rfl
    have t := y (test q i)
    simp only [Retry.Robust,right,keep]
    refine ⟨ih (routeDown l (test q) (test q i)) (d.filter _) (by omega)
      (inside.mpr ⟨r,rfl⟩) (by omega),?_⟩
    intro pos
    exact ih l d (by omega) r (by omega)

def program (ids : Word) (B : Nat) (xs : Word) (e T : Nat) :=
  buildPlan ids B (trials ids xs e) xs (max B T)

theorem runLaw (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (d : xs.Nodup) (e T : Nat) :
    Safe ids B (max B T) (program ids B xs e T) ∧
    ∀ i∈xs, Retry.Robust (reply ids B i) i (program ids B xs e T) e (trials ids xs e) := by
  refine ⟨safePlan h m l,?_⟩
  intro i r
  apply decode h m l d (Nat.le_max_left ..) r
  exact (same d).mpr ((cost d).mp (Nat.le_refl _))

#print axioms decode
#print axioms runLaw
end ForkPlan
end Envelope
