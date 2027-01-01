import TokenOrder
import Trace
namespace Atlas
variable {n : Nat}

open Trace
variable {T B : Type}

abbrev Reply (n : Nat) (B : Type) := Cube n × B
abbrev Source (n : Nat) (B : Type) := Point n → Reply n B
abbrev Scanner (n : Nat) (B : Type) := Observer (Point n) (Reply n B) (Reply n B) Unit

def Exact (key : Point n → T) (src : Source n B) :=
  ∀ x y, Fits (src x).1 y ↔ key x=key y

def boxes (src : Source n B) (xs : List (Point n)) := xs.map (fun x => (src x).1)
def scan : Nat → List (Cube n) → Scanner n B
  | 0,_ => .done ()
  | k+1,cs =>
    if mass cs=2^n then .done ()
    else .ask (Tokens.compressed cs) id (fun v => scan k (v.1::cs))

variable {key : Point n → T} {src : Source n B} {xs : List (Point n)}

theorem seen (h : Exact key src) (xs : List (Point n)) (y : Point n) :
    tally (boxes src xs) y=0 ↔ key y∉xs.map key := by
  rw [absent]
  unfold Exact at h
  simp [boxes,h]

theorem disjoint (h : Exact key src) (u : (xs.map key).Nodup) :
    Clean (ones n) (tally (boxes src xs)) := by
  induction xs with
  | nil => exact fun _ => Nat.zero_le _
  | cons x xs ih =>
    rw [List.map_cons,List.nodup_cons] at u
    intro y
    change bit (src x).1 y+tally (boxes src xs) y≤1
    rcases isBit (src x).1 y with ⟨e,p⟩|⟨e,_⟩
    · rw [e,(seen h xs y).mpr ((h x y).mp p ▸ u.1)]; decide
    · rw [e,Nat.zero_add]
      exact ih u.2 y

theorem finish (h : Exact key src) (u : (xs.map key).Nodup) :
    mass (boxes src xs) ≤ 2^n ∧
    (mass (boxes src xs)=2^n ↔ ∀ y, key y∈xs.map key) := by
  have p := stop _ (disjoint h u)
  refine ⟨p.1,p.2.trans ?_⟩
  constructor
  · intro v y
    obtain ⟨c,m,z⟩ := v y
    obtain ⟨x,b,rfl⟩ := List.mem_map.mp m
    exact List.mem_map.mpr ⟨x,b,(h x y).mp z⟩
  · intro v y
    obtain ⟨x,m,z⟩ := List.mem_map.mp (v y)
    exact ⟨_,List.mem_map.mpr ⟨x,m,rfl⟩,(h x y).mpr z⟩

theorem logBook (src : Source n B) (k : Nat) (cs : List (Cube n)) :
    log src (scan k cs)=(reads src (scan k cs)).map src := by
  induction k generalizing cs with
  | zero => rfl
  | succ k ih =>
    rw [scan]
    split
    · rfl
    · simp only [log,reads,id_eq,List.map_cons,ih]

#print axioms finish
#print axioms logBook
end Atlas
