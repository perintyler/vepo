import Std
namespace Binary
abbrev Word (n : Nat) := Fin n → Bool
variable {n : Nat}
def start (b : Bool) (w : Word n) : Word (n+1) := Fin.cases b w

def words : (n : Nat) → List (Word n)
  | 0 => [fun _ => false]
  | n+1 => (words n).map (start false) ++ (words n).map (start true)

theorem count : (words n).length = 2^n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [words,ih,Nat.pow_succ]; omega

theorem all (w : Word n) : w ∈ words n := by
  induction n with
  | zero =>
    apply List.mem_singleton.mpr
    funext i
    exact Fin.elim0 i
  | succ n ih =>
    let t : Word n := fun i => w i.succ
    have eq : start (w 0) t = w := by
      funext i
      cases i using Fin.cases <;> simp [start,t]
    simp only [words,List.mem_append,List.mem_map]
    cases h : w 0 <;> rw [h] at eq
    · exact Or.inl ⟨_,ih t,eq⟩
    · exact Or.inr ⟨_,ih t,eq⟩

theorem unique : (words n).Nodup := by
  induction n with
  | zero => simp [words]
  | succ n ih =>
    have part (b : Bool) : ((words n).map (start b)).Nodup := by
      apply List.Pairwise.map _ _ ih
      intro a c neq eq
      apply neq
      funext i
      simpa [start] using congrFun eq i.succ
    rw [words,List.nodup_append]
    refine ⟨part false,part true,?_⟩
    intro a ma b mb eq
    obtain ⟨x,_,rfl⟩ := List.mem_map.mp ma
    obtain ⟨y,_,rfl⟩ := List.mem_map.mp mb
    have := congrFun eq 0
    simp [start] at this

def Mixed (w : Word n) := w ≠ (fun _ => false) ∧ w ≠ (fun _ => true)
abbrev Path (n : Nat) := { w : Word n // Mixed w }

open Classical in
noncomputable def usable (n : Nat) :=
  ((words n).erase (fun _ => true)).erase (fun _ => false)

theorem capacity (h : 0 < n) :
    (usable n).Nodup ∧ (usable n).length = 2^n - 2 ∧ ∀ w, w ∈ usable n ↔ Mixed w := by
  classical
  have ne : (fun _ : Fin n => false) ≠ (fun _ => true) := by
    intro e
    have := congrFun e ⟨0,h⟩
    contradiction
  have one := unique (n:=n) |>.erase (fun _ => true)
  have m := unique.mem_erase_iff.mpr ⟨ne, all _⟩
  refine ⟨one.erase _,?_,fun w => ?_⟩
  · rw [usable,List.length_erase_of_mem m,List.length_erase_of_mem (all _),count]; omega
  · rw [usable,one.mem_erase_iff,unique.mem_erase_iff]
    simp [all,Mixed]

theorem limit {P : Type} (h : 0 < n) (f : P → Path n)
    (inj : ∀ a b, f a = f b → a = b) (ps : List P) (nd : ps.Nodup) :
    ps.length ≤ 2^n - 2 := by
  have nodup : (ps.map fun p => (f p).val).Nodup := by
    apply List.Pairwise.map _ _ nd
    exact fun i j ne e => ne (inj i j (Subtype.ext e))
  have sub : (ps.map fun p => (f p).val) ⊆ usable n := by
    intro w m
    obtain ⟨p,_,rfl⟩ := List.mem_map.mp m
    exact (capacity h).2.2 _ |>.mpr (f p).property
  simpa [(capacity h).2.1] using nodup.length_le_of_subset sub
#print axioms capacity
#print axioms limit
end Binary
