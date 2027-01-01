import TraceMenu
namespace Menus
namespace InfiniteMenu
open Shared

abbrev Word := Nat → Bool
def zero : Word := fun _ => false
def step (n : Nat) : Word := fun i => decide (n<i)
def legal (x : Word) := x=zero ∨ ∃ n, x=step n
def detect (x : Word) := x=zero

theorem different (n : Nat) : step n ≠ zero := by
  intro h
  have z := congrFun h (n+1)
  simp [step,zero] at z

theorem horizon (xs : List Word) :
    ∃ n, ∀ y∈xs, legal y → ∀ m≥n, (y m=false ↔ detect y) := by
  induction xs with
  | nil => exact ⟨0,by simp⟩
  | cons x xs ih =>
    obtain ⟨a,h⟩ := ih
    have e : ∃ b, legal x → ∀ m≥b, (x m=false ↔ detect x) := by
      by_cases u : legal x
      · rcases u with rfl|⟨b,rfl⟩
        · exact ⟨0,fun _ _ _ => by simp [zero,detect]⟩
        exact ⟨b+1,fun _ m q => by simp [detect,different,step,show b<m by omega]⟩
      · exact ⟨0,fun l => False.elim (u l)⟩
    obtain ⟨b,p⟩ := e
    refine ⟨a+b,?_⟩
    intro y l d m g
    rcases List.mem_cons.mp l with rfl|r
    · exact p d m (by omega)
    · exact h y r d m (by omega)

theorem finite (k : Nat) :
    Preserves legal (Views Nat Bool (k+1)) (exactOutputs Prop) (functional detect) := by
  apply (exactMap unitView).mpr
  rintro _ ⟨_,rfl⟩ x a ⟨y,h,rfl⟩ xs
  obtain ⟨n,u⟩ := horizon (x::xs)
  refine ⟨_,⟨[n],by simp,[n].map x,rfl⟩,rfl,?_⟩
  intro w m b e
  have f : w n=x n := by simpa using e
  refine ⟨detect w,rfl,(Eq.symm h).trans ?_⟩
  apply propext
  rw [← u x (by simp) a n (Nat.le_refl _),
    ← u w (by simp [m]) b n (Nat.le_refl _),f]

theorem unbounded (k : Nat) :
    ¬Pulls legal (Views Nat Bool k) (exactOutputs Prop) (functional detect) := by
  intro p
  obtain ⟨is,_,r⟩ := deterministic.mp p zero (.inl rfl)
  have cap (l : List Nat) : ∃ n, ∀ i∈l, i≤n := by
    induction l with
    | nil => exact ⟨0,by simp⟩
    | cons x xs ih =>
      obtain ⟨n,m⟩ := ih
      exact ⟨x+n,fun i a => by
        rcases List.mem_cons.mp a with rfl|b
        · omega
        · have := m i b; omega⟩
  obtain ⟨n,m⟩ := cap is
  have s := r (step n) (.inr ⟨n,rfl⟩) (fun i e => by simp [zero,step,m i e])
  exact different n (s.mp rfl)

#print axioms finite
#print axioms unbounded
end InfiniteMenu
end Menus
