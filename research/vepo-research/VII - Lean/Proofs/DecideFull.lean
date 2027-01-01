import DecideRaw
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}
variable {T : Table} {ids targets : Word}

open Prefix MaxKey

def maximal (T : Table) (u : Word) :=
  u.eraseDups.filter fun y => u.all fun x => x == y || !(T x y).isSome

def full (fork : Bool) (T : Table) (ids targets u v : Word) :=
  maximal T u == maximal T v && agree fork T ids targets u v

theorem ordered (h : Valid H I T) (o : Over I u) :
    maximal T u = maxima H u := by
  classical
  apply List.filter_congr
  intro y _
  rw [Bool.eq_iff_iff,List.all_eq_true,decide_eq_true_eq]
  constructor
  · intro t x m ne e
    have a := t x m
    simp [ne,(h.reached x (o x m) y).mpr e] at a
  intro t x m
  by_cases e : x=y
  · simp [e]
  have z := mt (h.reached x (o x m) y).mp (t x m e)
  simp [z]

theorem decideFull (fork : Bool) (h : Valid H I T) (a : Listed I H ids targets)
    (o : Over I u) (r : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (cutoff : Bound I H B) (s : Strict H I) :
    full fork T ids targets u v = true ↔
      Full H I u v (if fork then fun _ => True else NoFork) := by
  rw [full,Bool.and_eq_true,beq_iff_eq,ordered h o,ordered h r]
  cases fork
  · rw [oldTest h a o r l g]
    exact (unaryFull cutoff s o r l g).symm
  rw [forkTest h a o r]
  exact (Residual.fullLaw (fun _ _ => trivial) cutoff s o r l g).symm

#print axioms decideFull
end Winners
end Envelope
