import SearchRadius
namespace Comparator
namespace Search
namespace Fringe
open Transcript
variable {m n a b i j k : Nat} {ds : List Nat}

abbrev Pair (m n : Nat) := Grid [m,n]
abbrev Plan (m n : Nat) := Tree (Pair m n) Bool (Pair m n)
abbrev Probe (m : Nat) := Tree (Level m) Bool (Level m)

def one (t : Probe m) : Tree (Grid [m]) Bool (Grid [m]) :=
  descend (ds:=[]) t (.stop ())

def both (t : Probe m) (u : Probe n) : Plan m n :=
  descend (ds:=[n]) t (one u)

def ok (x : Level m) (t : Probe m) (k : Nat) :=
  readout (compareAt x) t=x ∧ (trace (compareAt x) t).length≤k

def done (x : Pair m n) (t : Plan m n) (k : Nat) :=
  readout (answer [m,n] x) t=x ∧ (trace (answer [m,n] x) t).length≤k

theorem parallel {t : Probe m} {u : Probe n} {x : Pair m n}
    (l : ok x.1 t i) (r : ok x.2.1 u j) : done x (both t u) (i+j) := by
  obtain ⟨g,h⟩ := descendLaw (ds:=[n]) t (one u) x
  obtain ⟨p,q⟩ := descendLaw (ds:=[]) u (.stop ()) x.2
  unfold one at g h
  refine ⟨g.trans (Prod.ext l.1 (p.trans (Prod.ext r.1 (Subsingleton.elim _ _)))),?_⟩
  unfold both one
  rw [h,q]
  simpa [trace] using Nat.add_le_add l.2 r.2

def lastTest (m : Nat) := clip m 1

theorem lastLaw (p : 0<m) (x : Level m) :
    compareAt x (lastTest m)=true ↔ x.val<m := by
  simp [lastTest,clip,compareAt,Nat.min_eq_left p]

theorem inner {x : Level (2^a)} (h : x.val<2^a) : ok x (bisect _ a 0) a := by
  obtain ⟨p,q,_⟩ := interval (lo:=0) (b:=a) x (by omega) (by omega) (by omega)
  exact ⟨p,Nat.le_of_eq q⟩

theorem outer {x : Level m} (h : ¬x.val<m) : ok x (.stop (Fin.last m)) 0 := by
  refine ⟨Fin.ext ?_,Nat.le_refl _⟩
  simp [readout]
  omega

def full (a : Nat) : Probe (2^a) :=
  .ask (lastTest _) (fun r => if r then bisect _ a 0 else .stop (Fin.last _))

theorem anyValue (x : Level (2^a)) : ok x (full a) (a+1) := by
  unfold ok
  rw [full,readout,trace,List.length_cons]
  simp only [lastLaw (Nat.two_pow_pos a)]
  split
  · rename_i h
    exact ⟨(inner h).1,Nat.succ_le_succ (inner h).2⟩
  rename_i h
  exact ⟨(outer h).1,Nat.succ_le_succ (Nat.zero_le _)⟩

#print axioms parallel
#print axioms anyValue
end Fringe
end Search
end Comparator
