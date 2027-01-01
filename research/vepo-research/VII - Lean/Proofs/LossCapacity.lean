import LossCover
import DirectLower
namespace Envelope
namespace FixedLoss
open PairOracle
variable {Q R α : Type} {k e m a b i j n : Nat} {F : Nat → α}

variable {xs : Word} {ps : List Pair}

def need (r n : Nat) := if r=0 then 0 else max n ((r*n+1)/2)

theorem unroll (ps : List Pair) (i : Nat) :
    hits i ps ≤ (Promise.points ps).count i ∧ hits i ps ≤ ps.length := by
  induction ps with
  | nil => simp [Promise.points,hits]
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    rw [Promise.points,List.count_cons,List.count_cons,hits,List.length_cons]
    simp only [beq_iff_eq];grind

theorem multiple (xs : Word) (n : Nat) : (xs.map (fun _ => n)).sum=xs.length*n := by
  induction xs with
  | nil => simp
  | cons x xs ih => rw [List.map_cons,List.sum_cons,ih,List.length_cons,Nat.add_mul,Nat.one_mul];omega

theorem capacity (h : Cover xs n ps) (d : xs.Nodup) : need xs.length n ≤ ps.length := by
  have b := DirectSum.monotone xs (fun _ => n) (fun i => (Promise.points ps).count i)
    (fun i t => Nat.le_trans (h i t) (unroll ps i).1)
  have z := DirectSum.disjoint xs (Promise.points ps) d
  rw [multiple] at b
  rw [Promise.count] at z
  unfold need
  split
  · omega
  rename_i y
  obtain ⟨i,t⟩ := List.exists_mem_of_ne_nil xs (by grind)
  have r := Nat.le_trans (h _ t) (unroll ps i).2
  omega

#print axioms capacity
end FixedLoss
end Envelope
