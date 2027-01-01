import SearchTree
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

def clip (m r : Nat) : Level m := ⟨min r m,by omega⟩

def half (m b lo : Nat) := clip m (m+1-(lo+2^b))

def bisect (m : Nat) : Nat → Nat → Tree (Level m) Bool (Level m)
  | 0,lo => .stop (clip m lo)
  | b+1,lo => .ask (half m b lo) fun a =>
      bisect m b (if a then lo else lo+2^b)

def compareAt (x y : Level m) := decide (x.val+y.val<m+1)

theorem interval (x : Level m) (f : lo+2^b≤m+1)
    (p : lo≤x.val) (q : x.val<lo+2^b) :
    readout (compareAt x) (bisect m b lo)=x ∧
    (trace (compareAt x) (bisect m b lo)).length=b ∧
    ∀ y∈trace (compareAt x) (bisect m b lo), 0<y.val := by
  induction b generalizing lo with
  | zero =>
    simp only [Nat.pow_zero] at q
    refine ⟨Fin.ext ?_,rfl,by simp [bisect,trace]⟩
    simp [bisect,readout,clip]
    omega
  | succ b ih =>
    rw [Nat.pow_succ] at f q
    have t := Nat.two_pow_pos b
    have u : (half m b lo).val=m+1-(lo+2^b) := by simp [half,clip];omega
    have r : compareAt x (half m b lo)=true ↔ x.val<lo+2^b := by
      simp [compareAt,u];omega
    let next := if compareAt x (half m b lo) then lo else lo+2^b
    have a : next+2^b≤m+1 ∧ next≤x.val ∧ x.val<next+2^b := by
      simp only [next,r]
      split <;> omega
    obtain ⟨d,l,g⟩ := ih a.1 a.2.1 a.2.2
    rw [bisect,readout,trace,List.length_cons]
    refine ⟨d,congrArg Nat.succ l,?_⟩
    intro y h
    rcases List.mem_cons.mp h with rfl|k
    · omega
    exact g _ k

def descend (t : Tree (Level m) Bool (Level m))
    (u : Tree (Grid ds) Bool (Grid ds)) :
    Tree (Grid (m::ds)) Bool (Grid (m::ds)) :=
  chain (fun i => (i,origin ds)) t fun i =>
    chain (fun j => (0,j)) u fun j => .stop (i,j)

theorem descendLaw (t : Tree (Level m) Bool (Level m))
    (u : Tree (Grid ds) Bool (Grid ds)) (x : Grid (m::ds)) :
    readout (answer (m::ds) x) (descend t u)=
      (readout (compareAt x.1) t, readout (answer ds x.2) u) ∧
    trace (answer (m::ds) x) (descend t u)=
      (trace (compareAt x.1) t).map (fun i => (i,origin ds)) ++
      (trace (answer ds x.2) u).map (fun j => (0,j)) := by
  have a (i : Level m) : answer (m::ds) x (i,origin ds)=compareAt x.1 i := by
    simp [answer,alwaysTrue,compareAt]
  have c (j : Grid ds) : answer (m::ds) x (0,j)=answer ds x.2 j := by
    simp [answer,x.1.isLt]
  unfold descend
  rw [(bindLaw _ _ _ _ _ a).1,(bindLaw _ _ _ _ _ c).1,
      (bindLaw _ _ _ _ _ a).2,(bindLaw _ _ _ _ _ c).2]
  simp [trace,readout]

#print axioms interval
#print axioms descendLaw
end Search
end Comparator
