import CubeVolume
namespace Comparator
namespace Search
namespace Cube
open Transcript
variable {m n a b i j k : Nat} {ds : List Nat}

abbrev Problem (ds : List Nat) := Tree (Grid ds) Bool (Grid ds)

def localSolve (xs : List (Grid ds)) (t : Problem ds) (k : Nat) :=
  ∀ x∈xs, readout (answer ds x) t=x ∧ (trace (answer ds x) t).length≤k

theorem limit {xs : List (Grid ds)} {t : Problem ds}
    (d : xs.Nodup) (h : localSolve xs t k) : xs.length≤2^k := by
  have p : xs⊆outcomes k t := by
    intro x m
    exact (h x m).1 ▸ reaches t _ (h x m).2
  exact Nat.le_trans (d.length_le_of_subset p) (capacity t k)

theorem split {xs : List (Grid ds)} {t : Problem ds}
    (d : xs.Nodup) (h : localSolve xs t (k+1)) (p : 1<xs.length) :
    ∃ y, xs.countP (detects y)≤2^k ∧ xs.length≤xs.countP (detects y)+2^k ∧
      ∃ u, localSolve (xs.filter fun x => !(detects y x)) u k := by
  cases t with
  | stop z =>
    have r : xs⊆[z] := fun {x} m => List.mem_singleton.mpr (h x m).1.symm
    exact False.elim (Nat.not_le_of_lt p (d.length_le_of_subset r))
  | ask y g =>
    have a : localSolve (xs.filter (detects y)) (g true) k := by
      intro x m
      obtain ⟨b,q⟩ := List.mem_filter.mp m
      obtain ⟨l,r⟩ := h _ b
      unfold detects at q
      rw [readout,q] at l
      rw [trace,List.length_cons,q] at r
      exact ⟨l,by omega⟩
    have b : localSolve (xs.filter fun x => !(detects y x)) (g false) k := by
      intro x m
      obtain ⟨f,q⟩ := List.mem_filter.mp m
      obtain ⟨l,r⟩ := h _ f
      have e : answer ds x y=false := by simpa [detects] using q
      rw [readout,e] at l
      rw [trace,List.length_cons,e] at r
      exact ⟨l,by omega⟩
    refine ⟨y,?_,?_,_,b⟩
    · rw [List.countP_eq_length_filter]
      exact limit (d.filter _) a
    have z := (List.filter_append_perm (detects y) xs).length_eq
    rw [List.length_append] at z
    rw [List.countP_eq_length_filter]
    have := limit (d.filter _) b
    omega

abbrev Five := Grid [4,4,4]
def corner : Five := (1,1,1,())

def vol (x y z : Fin 5) := (5-x.val)*((5-y.val)*(5-z.val))

theorem formula (q : Five) : cnt (ds:=[4,4,4]) q = vol q.1 q.2.1 q.2.2.1 := by
  rcases q with ⟨i,j,k,⟨⟩⟩
  rw [productCount (ds:=[4,4]) i (j,k,()),productCount (ds:=[4]) j (k,()),productCount (ds:=[]) k (),show cnt (ds:=[]) ()=1 from rfl,Nat.mul_one]
  rfl

theorem opening :
    ∀ x y z : Fin 5, 61≤vol x y z → vol x y z≤64 → x=1 ∧ y=1 ∧ z=1 := by decide

theorem exclusion :
    ∀ x y z : Fin 5, let n := vol x y z-vol (max 1 x) (max 1 y) (max 1 z)
                     n<29 ∨ 32<n := by decide

#print axioms split
#print axioms exclusion
end Cube
end Search
end Comparator
