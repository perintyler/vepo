import OrbitLaw
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}
namespace Parity
variable {n : Nat}
abbrev Bits (n : Nat) := Fin n → Bool
def put (b : Bool) (v : Bits n) : Bits (n+1) := Fin.cases b v
def full (n) : Bits n := fun _ => true
def mask (x v : Bits n) : Bits n := fun i => x i && v i

def side : (n : Nat) → Bool → List (Bits n)
  | 0,b => if b then [full 0] else []
  | n+1,b => (side n b).map (put true) ++ (side n (!b)).map (put false)

theorem sized (n : Nat) (b : Bool) : (side (n+1) b).length=2^n := by
  induction n generalizing b with
  | zero => cases b <;> simp [side]
  | succ n ih => rw [side,List.length_append,List.length_map,List.length_map,ih,ih]; omega

theorem present (n : Nat) (b : Bool) : full n ∈ side n b ↔ b=true := by
  induction n generalizing b with
  | zero => cases b <;> simp [side]
  | succ n ih =>
    have t (v : Bits n) : put true v=full (n+1) ↔ v=full n := by
      constructor
      · intro e
        funext i
        exact congrFun e i.succ
      · rintro rfl
        funext i
        cases i using Fin.cases <;> rfl
    have f (v : Bits n) : put false v≠full (n+1) := by
      intro e
      have := congrFun e 0
      contradiction
    rw [side]
    simp [t,f,ih]

theorem splitMask (x : Bits (n+1)) (b : Bool) :
    mask x ∘ put (n:=n) b=put (x 0 && b) ∘ mask (x ∘ Fin.succ) := by
  funext v i
  cases i using Fin.cases <;> rfl

theorem cancelPair (x : Bits n) (zero : ∃ i, x i=false) :
    ((side n true).map (mask x)).Perm ((side n false).map (mask x)) := by
  induction n with
  | zero =>
    obtain ⟨i,_⟩ := zero
    exact Fin.elim0 i
  | succ n ih =>
    simp only [side]
    simp only [List.map_append,List.map_map,splitMask,Bool.not_true,Bool.not_false]
    cases h : x 0 with
    | false =>
      simp only [Bool.false_and]
      exact List.perm_append_comm
    | true =>
      have u : ∃ i, (x ∘ Fin.succ) i=false := by
        obtain ⟨i,z⟩ := zero
        cases i using Fin.cases with
        | zero => simp [h] at z
        | succ i => exact ⟨_,z⟩
      have m := ih _ u
      have v := (m.map (put true)).append (m.symm.map (put false))
      simpa only [List.map_map,h,Bool.true_and] using v

def select (v : Bits n) : Route (Fin n) (Fin n) Bool :=
  fun i => if v i then .inr i else .inl false

def choices (n : Nat) (b : Bool) := (side n b).map select

theorem realized (x : Bits n) (b : Bool) :
    samples (routes (choices n b)) x = (side n b).map (mask x) := by
  have t : (fun r => applyRoute (select r) x)=mask x := by
    funext v i
    cases e : v i <;> simp [applyRoute,select,mask,e]
  simp only [samples,routes,choices,List.map_map,Function.comp_def,t]
#print axioms cancelPair
end Parity
end Orbit
end Menus

