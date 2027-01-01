import SharpOdd
namespace Envelope
namespace HistorySharp
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

def part (n : Nat) := if n%4=0 then n/2-1 else n/2-2

theorem parts (l : 8≤n) (c : n%2=0) :
    2≤part n ∧ part n+2≤n ∧ Nat.Coprime n (part n) := by
  have o : part n%2=1 := by unfold part;split <;> omega
  have r : Nat.Coprime 2 (part n) := by
    rw [Nat.Coprime,Nat.gcd_rec,o]
    decide
  refine ⟨by unfold part;split <;> omega,by unfold part;split <;> omega,?_⟩
  have j : Nat.gcd n (part n) ∣ n-2*part n :=
    Nat.dvd_sub (Nat.gcd_dvd_left ..) (Nat.dvd_mul_left_of_dvd (Nat.gcd_dvd_right ..) 2)
  have e := Nat.gcd_dvd_gcd_of_dvd_left (part n) j
  rw [Nat.gcd_eq_left (Nat.gcd_dvd_right ..)] at e
  have q : n-2*part n=2 ∨ n-2*part n=2*2 := by unfold part;split <;> omega
  apply Nat.dvd_one.mp
  rcases q with y|y
  · rwa [y,show Nat.gcd 2 (part n)=1 from r] at e
  rwa [y,show Nat.gcd (2*2) (part n)=1 from r.mul_left r] at e

def blocks (n a : Nat) : Word := List.replicate a 0 ++ List.replicate (n-a) 1

theorem counts (l : 2≤a) (b : a+2≤n) :
    (blocks n a).length=n ∧ (blocks n a).count 0=a ∧ (blocks n a).count 1=n-a ∧
    ∀ i, i∈blocks n a ↔ i=0 ∨ i=1 := by
  have z : 0∉List.replicate (n-a) (1:Nat) := by simp [List.mem_replicate]
  have o : 1∉List.replicate a (0:Nat) := by simp [List.mem_replicate]
  simp [blocks,List.count_eq_zero_of_not_mem z,List.count_eq_zero_of_not_mem o,
    List.mem_replicate,show a≠0 by omega,show n-a≠0 by omega]
  omega

#print axioms parts
#print axioms counts
end HistorySharp
end Envelope
