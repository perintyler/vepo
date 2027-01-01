import CubeSplit
namespace Comparator
namespace Search
namespace Cube
open Transcript
variable {m n a b i j k : Nat} {ds : List Nat}

def shell := (states [4,4,4]).filter (fun x => !(detects corner x))

theorem diff (y : Grid ds) :
    cnt y+((states ds).filter (fun x => !(detects y x))).length=volume ds := by
  have g := (List.filter_append_perm (detects y) (states ds)).length_eq
  rw [List.length_append,← List.countP_eq_length_filter,(count _).2] at g
  exact g

theorem shellSize : shell.length=61 := by
  have g := diff (ds:=[4,4,4]) corner
  rw [formula] at g
  have e : vol corner.1 corner.2.1 corner.2.2.1=64 := rfl
  rw [e,show volume [4,4,4]=125 from rfl] at g
  exact Nat.add_left_cancel (n:=64) (m:=shell.length) (k:=61) g

theorem impossible (t : Problem [4,4,4]) : ¬localSolve shell t 6 := by
  intro h
  obtain ⟨y,a,b,_⟩ := split (xs:=shell) ((count _).1.filter _) h (by rw [shellSize];decide)
  have q := shellCount (ds:=[4,4,4]) corner y
  rw [formula,formula] at q
  have e := exclusion y.1 y.2.1 y.2.2.1
  change shell.countP (detects y)+vol (max 1 y.1) (max 1 y.2.1)
    (max 1 y.2.2.1)=vol y.1 y.2.1 y.2.2.1 at q
  rw [shellSize] at b
  omega

theorem lower {t : Problem [4,4,4]} (h : solves [4,4,4] t k) : 8≤k := by
  apply Nat.le_of_not_gt
  intro w
  have r : localSolve (states [4,4,4]) t 7 :=
    fun x _ => ⟨(h x).1,Nat.le_trans (h x).2 (by omega)⟩
  obtain ⟨y,a,b,u,c⟩ := split (count _).1 r (by rw [(count _).2];decide)
  rw [(count _).2] at b
  change cnt (ds:=[4,4,4]) y≤64 at a
  change 125≤cnt (ds:=[4,4,4]) y+64 at b
  rw [formula] at a b
  obtain ⟨f,g,l⟩ := opening _ _ _ (by omega) a
  have e : y=corner := Prod.ext f (Prod.ext g (Prod.ext l (Subsingleton.elim _ _)))
  subst y
  exact impossible u c

def eight : Problem [4,4,4] := descend (ds:=[4,4]) (Fringe.full 2) (Fringe.search 2 2)

theorem upper : solves [4,4,4] eight 8 := by
  intro x
  have h := Fringe.whole (a:=2) (b:=2) (by decide) (by decide) x.2
  have g := Fringe.anyValue (a:=2) x.1
  obtain ⟨a,b⟩ := descendLaw (ds:=[4,4]) (Fringe.full 2) (Fringe.search 2 2) x
  refine ⟨a.trans (Prod.ext g.1 h.1),?_⟩
  have p := Nat.add_le_add g.2 h.2
  have z := congrArg List.length b
  rw [List.length_append,List.length_map,List.length_map] at z
  exact Nat.le_trans (Nat.le_of_eq z) p

theorem price : (∃ t, solves [4,4,4] t k) ↔ 8≤k :=
  ⟨fun ⟨_,h⟩ => lower h,fun h => ⟨eight,fun x =>
    ⟨(upper x).1,Nat.le_trans (upper x).2 h⟩⟩⟩

#print axioms price
end Cube
end Search
end Comparator
