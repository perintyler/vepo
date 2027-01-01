import ForkSchedule
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

variable {Q : Type} {f : Nat → Q → Bool} {xs ys : Word} {qs : List Q}

open Conformance
abbrev Threshold := {r : Test // Panel.Admissible ports r}

def checkBit (i : Nat) (q : Threshold) := Panel.bit (base i) q.val

theorem thresholdGap (a : 2≤i) (ts : List Threshold) :
    gap checkBit i 0 ts ≤ (ts.map fun q => q.val.label).count i := by
  induction ts with
  | nil => simp [gap]
  | cons q ts ih =>
    simp only [gap,List.countP_cons,List.map_cons,List.count_cons,beq_iff_eq] at *
    by_cases v : q.val.label=i
    · rw [ite_eq_left v]
      split <;> omega
    have h : checkBit i q=checkBit 0 q := by
      simp [checkBit,base,show i≠0 by omega,Panel.cannot v q.property]
    simpa [v,h] using ih

theorem thresholdLower {ts : List Threshold} (p : Fixed (labels n) checkBit e ts) :
    n*(e+1)≤ts.length := by
  let ys := ts.map fun q => q.val.label
  have u : ∀ i∈List.range' 2 n, e+1≤ys.count i := by
    intro i t
    have a := (List.mem_range'_1.mp t).1
    exact Nat.le_trans (p i (List.mem_cons_of_mem _ t) 0 List.mem_cons_self (by omega))
      (thresholdGap a ts)
  simpa [ys] using Nat.le_trans (floorCost u) (capacity (List.nodup_range' 1))

def solo (c : Nat) : Threshold :=
  ⟨⟨ports,c,2⟩,by simp [Panel.Admissible,ports,Over,visible]⟩

theorem bits (a : 2≤c) : checkBit i (solo c)=singles i c := by
  rw [Bool.eq_iff_iff,checkBit,Panel.bitLaw (solo c).property.1,
    and_iff_left (solo c).property.2,singles,decide_eq_true_eq]
  exact criterion a

theorem mapSolo (a : ∀ c∈xs, 2≤c) :
    gap checkBit i j (xs.map solo)=gap singles i j xs := by
  induction xs with
  | nil => rfl
  | cons c xs ih =>
    specialize ih (fun _ t => a _ (List.mem_cons_of_mem _ t))
    simp only [gap,List.map_cons,List.countP_cons,bits (a _ List.mem_cons_self)] at *
    rw [ih]

theorem thresholdExact :
    (∃ ts, ts.length≤k ∧ Fixed (labels n) checkBit e ts) ↔ n*(e+1)≤k := by
  constructor
  · rintro ⟨_,l,p⟩
    exact Nat.le_trans (thresholdLower p) l
  intro a
  let xs := stretch (e+1) (List.range' 2 n)
  have t : ∀ c∈xs, 2≤c := by
    simp [xs,stretch,List.mem_range'_1]
    grind
  refine ⟨xs.map solo,by simpa [xs,copies],?_⟩
  intro i m j u v
  rw [mapSolo t,charge v]
  rcases List.mem_cons.mp m with rfl|w
  · have g := selectCost (e+1) ((List.mem_cons.mp u).resolve_left (Ne.symm v))
    unfold xs
    omega
  have g := selectCost (e+1) w
  unfold xs
  omega

#print axioms thresholdExact
end ForkTests
end Envelope
