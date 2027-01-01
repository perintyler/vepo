import FringeSplit
namespace Comparator
namespace Search
namespace Fringe
open Transcript
variable {m n a b i j k : Nat} {ds : List Nat}

def apart (q : Pair m n) := q.1.val=0 ∨ q.2.1.val=0

def solvesPart (xs : List (Level m)) (ys : List (Level n)) (t : Plan m n) (k : Nat) :=
  ∀ x∈xs, ∀ y∈ys, done (x,y,()) t k

theorem costly {t : Plan m n} {xs : List (Level m)} {ys : List (Level n)}
    (u : xs.Nodup) (v : ys.Nodup) (p : demand i xs) (q : demand j ys)
    (a : legal apart t) (h : solvesPart xs ys t k) : i+j≤k := by
  induction t generalizing xs ys i j k with
  | stop s =>
    obtain ⟨x,r⟩ := inhabitedList p
    obtain ⟨y,l⟩ := inhabitedList q
    have g := need u p (fun i b i' c => congrArg Prod.fst
      ((h i b y l).1.symm.trans (h i' c y l).1))
    have f := need v q (fun j b j' c => congrArg (fun t => t.2.1)
      ((h x r j b).1.symm.trans (h x r j' c).1))
    omega
  | ask z f ih =>
    have w (x) (b : x∈xs) (y) (c : y∈ys) (r : Bool)
        (e : answer [m,n] (x,y,()) z=r) : done (x,y,()) (f r) (k-1) := by
      obtain ⟨g,d⟩ := h x b y c
      rw [readout,e] at g
      rw [trace,List.length_cons,e] at d
      exact ⟨g,by omega⟩
    obtain ⟨x,r⟩ := inhabitedList p
    obtain ⟨y,l⟩ := inhabitedList q
    have c := (h x r y l).2
    rw [trace,List.length_cons] at c
    rcases a.1 with g|g
    · obtain ⟨s,ys',b,o,d⟩ := splitSide q (fun y => compareAt y z.2.1)
      have t := ih s u (v.sublist b) p o (a.2 s) (k:=k-1) (by
        intro x r y l
        apply w x r y (b.subset l)
        simpa [answer,g,x.isLt,compareAt] using d y l)
      omega
    obtain ⟨s,xs',b,o,d⟩ := splitSide p (fun x => compareAt x z.1)
    have t := ih s (u.sublist b) v o q (a.2 s) (k:=k-1) (by
      intro x r y l
      apply w x (b.subset r) y l
      simpa [answer,g,y.isLt,compareAt] using d x r)
    omega

theorem mixed {t : Plan (2^a) (2^b)} (h : solves [2^a,2^b] t (a+b+1)) :
    ∃ x, ∃ y∈trace (answer [2^a,2^b] x) t, ¬apart y := by
  classical
  apply Classical.byContradiction
  intro g
  let d := origin [2^a,2^b]
  have p (a : Nat) : demand (a+1) (List.finRange (2^a+1)) := by simp [demand]
  have z := costly (List.nodup_finRange _) (List.nodup_finRange _) (p a) (p b)
    (restricted apart d t) (k:=a+b+1) (by
      intro x _ y _
      let f := answer [2^a,2^b] (x,y,())
      have v := keep apart f d t (fun r m => Classical.byContradiction fun k =>
        g ⟨(x,y,()),r,m,k⟩)
      unfold done
      exact ⟨v.1.trans (h _).1, Nat.le_trans (Nat.le_of_eq (congrArg List.length v.2)) (h _).2⟩)
  omega

#print axioms mixed
end Fringe
end Search
end Comparator
