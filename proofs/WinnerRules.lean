import ExpandCounts
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}

abbrev Table := Nat → Nat → Option Nat
variable {T : Table}

structure Valid (H : Row) (I : Nat → Prop) (T : Table) : Prop where
  reached : ∀ x, I x → ∀ i, (T x i).isSome = true ↔ Reach H x i
  costed : ∀ x, I x → ∀ i, Reach H x i → (T x i).getD 0 = dist H x i

def hit (ok : Nat → Bool) : Rule Nat :=
  ⟨fun x => if ok x then 1 else 0, 1⟩

def miss (T : Table) (j : Nat) := hit (fun x => (T x j).isNone)
def includeID (i : Nat) := hit (· == i)

def beat (T : Table) (i j : Nat) : Rule Nat :=
  ⟨fun x => ((T x j).getD 0 : Int) - ((T x i).getD 0 : Int), if i ≤ j then 0 else 1⟩

theorem hitLaw (ok : Nat → Bool) :
    Holds xs ys (hit ok) ↔ ∃ x ∈ expand xs ys, ok x = true := by
  unfold Holds
  rw [dotExpand]
  suffices h : ∀ u : Word,
      (0 ≤ (u.map (hit ok).coeff).sum) ∧
      (1 ≤ (u.map (hit ok).coeff).sum ↔ ∃ x ∈ u, ok x = true) from h _ |>.2
  intro u
  induction u with
  | nil => simp
  | cons x u ih =>
    obtain ⟨a,b⟩ := ih
    by_cases t : ok x = true
    · simp only [List.map_cons,List.sum_cons]
      have e : (hit ok).coeff x = 1 := by simp [hit,t]
      rw [e]
      exact ⟨by omega,fun _ => ⟨x,by simp,t⟩,fun _ => by omega⟩
    simp [show (hit ok).coeff x=0 by simp [hit,t],t,a,b]

theorem includeLaw :
    Holds xs ys (includeID i) ↔ i ∈ expand xs ys := by
  simp [includeID,hitLaw]

theorem missLaw (h : Valid H I T) (o : Over I (expand xs ys)) :
    Holds xs ys (miss T j) ↔ ¬ Common H (expand xs ys) j := by
  rw [miss,hitLaw]
  constructor
  · rintro ⟨x,m,e⟩ t
    have := (h.reached _ (o x m) j).mpr (t x m)
    cases g : T x j <;> simp [g] at *
  intro t
  apply Classical.byContradiction
  intro neg
  apply t
  intro x m
  apply (h.reached _ (o x m) j).mp
  have a : ¬ (T x j).isNone = true := fun e => neg ⟨x,m,e⟩
  cases g : T x j <;> simp [g] at *

theorem sumGap (h : Valid H I T) (o : Over I w) (p : Common H w i) (q : Common H w j) :
    (w.map (beat T i j).coeff).sum = (cost H w j : Int) - cost H w i := by
  induction w with
  | nil => simp [cost]
  | cons x w ih =>
    have t : (beat T i j).coeff x = (dist H x j : Int) - dist H x i := by
      simp [beat,h.costed x (o x (by simp)) j (q x (by simp)),
        h.costed x (o x (by simp)) i (p x (by simp))]
    rw [List.map_cons,List.sum_cons,t,ih (fun _ m => o _ (List.mem_cons_of_mem _ m))
      (fun _ m => p _ (List.mem_cons_of_mem _ m)) (fun _ m => q _ (List.mem_cons_of_mem _ m))]
    simp only [cost,List.map_cons,List.sum_cons,Int.natCast_add]
    omega

theorem beatLaw (h : Valid H I T) (o : Over I (expand xs ys))
    (p : Common H (expand xs ys) i) (q : Common H (expand xs ys) j) :
    Holds xs ys (beat T i j) ↔
      Before (cost H (expand xs ys) i) i (cost H (expand xs ys) j) j := by
  unfold Holds
  rw [dotExpand,sumGap h o p q]
  simp only [beat,Before]
  split <;> omega

#print axioms missLaw
#print axioms beatLaw
end Winners
end Envelope
