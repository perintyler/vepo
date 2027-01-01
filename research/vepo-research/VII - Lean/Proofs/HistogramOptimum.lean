import HistogramPeak
namespace Envelope
namespace Histogram
open Classes FixedLoss
variable {α : Type} [DecidableEq α] {F : Nat → α} {xs : Word} {ys : List α}
  {i j n : Nat}

def cost (zs : List α) := min (need (zs.length-peak zs) 2)
  (packed zs.length (pairs zs (unique zs)))

def outputs (m : Nat) (F : Nat → α) := (PrivateQuery.labels m).map F

theorem optimum (m k : Nat) (F : Nat → α) :
    (∃ qs, Identifies m (Target.observe m) F qs ∧ qs.length≤k) ↔
      cost (outputs m F) ≤ k := by
  rw [Classes.optimum,price (PrivateQuery.labels m) F k List.nodup_range']
  simp only [outputs,cost,List.length_map]

def left (i : Nat) := [0,0,0,1,1,1,2,3,4][i-1]?.getD 0
def right (i : Nat) := [0,0,0,1,1,2,2,3,4][i-1]?.getD 0

def coarse (ys : List α) := (ys.length,(unique ys).length,peak ys)

theorem collision : coarse (outputs 9 left) = (9,5,3) ∧
    coarse (outputs 9 right) = (9,5,3) ∧ cost (outputs 9 left)=6 ∧
    cost (outputs 9 right)=5 := by decide

theorem interferes :
    (¬ ∃ qs, Identifies 9 (Target.observe 9) left qs ∧ qs.length≤5) ∧
    (∃ qs, Identifies 9 (Target.observe 9) right qs ∧ qs.length≤5) := by
  rw [optimum,optimum,collision.2.2.1,collision.2.2.2]
  decide

#print axioms optimum
#print axioms collision
#print axioms interferes
end Histogram
end Envelope
