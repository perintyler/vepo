import FringeSearch
namespace Comparator
namespace Search
namespace Fringe
open Transcript
variable {m n a b i j k : Nat} {ds : List Nat}

variable {A B : Type}

def demand : Nat → List A → Prop
  | 0,xs => 0<xs.length
  | i+1,xs => 2^i<xs.length

theorem inhabitedList {xs : List A} (p : demand i xs) : ∃ x, x∈xs := by
  have h : 0<xs.length := by
    cases i with
    | zero => exact p
    | succ i => exact Nat.lt_trans (Nat.two_pow_pos i) p
  exact List.exists_mem_of_ne_nil _ (List.ne_nil_of_length_pos h)

theorem splitSide {xs : List A} (p : demand i xs) (f : A → Bool) :
    ∃ z, ∃ ys : List A, ys.Sublist xs ∧ demand (i-1) ys ∧ ∀ y∈ys, f y=z := by
  let u := xs.filter f
  let v := xs.filter fun x => !(f x)
  have l : u.length+v.length=xs.length := by
    rw [← List.length_append]
    exact (List.filter_append_perm f xs).length_eq
  have h : demand (i-1) u ∨ demand (i-1) v := by
    cases i with
    | zero => simp [demand] at *;omega
    | succ i =>
      cases i with
      | zero => simp [demand] at *;omega
      | succ i =>
        simp only [demand,Nat.pow_succ,Nat.add_sub_cancel] at *
        omega
  rcases h with a|a
  · exact ⟨true,u,List.filter_sublist,a,fun _ m => (List.mem_filter.mp m).2⟩
  exact ⟨false,v,List.filter_sublist,a,fun _ m => by simpa using (List.mem_filter.mp m).2⟩

theorem need {xs : List A} (d : xs.Nodup) (p : demand i xs) (h : ∀ x∈xs, ∀ y∈xs, x=y) :
    i=0 := by
  obtain ⟨x,m⟩ := inhabitedList p
  have u : xs ⊆ [x] := fun {y} t => List.mem_singleton.mpr (h _ t _ m)
  have v : xs.length≤1 := d.length_le_of_subset u
  cases i with
  | zero => rfl
  | succ i =>
    have l : 2^i<xs.length := p
    have := Nat.two_pow_pos i
    omega

#print axioms splitSide
end Fringe
end Search
end Comparator
