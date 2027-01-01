import CutPooled
namespace CutModel
namespace Residue

abbrev Tests := List (Nat × Bool)
def gave (l : Tests) : Test := fun i b => (i,b)∈l
def Agree (A : Test) (x : Bits) := ∀ i b, A i b → x i=b
def Compatible (T : Family) (A : Test) :=
  ∀ i u j v, A i u → A j v → Possible T i u j v
def Small (T : Family) :=
  ∀ l, Compatible T (gave l) → Allows T (gave l)
def Compact (T : Family) :=
  ∀ A : Test, (∀ l, (∀ i b, gave l i b → A i b) → Allows T (gave l)) → Allows T A
def maj (x y z : Bits) : Bits :=
  fun i => (x i && y i) || (y i && z i) || (x i && z i)
def Majority (T : Family) := ∀ x y z, T x → T y → T z → T (maj x y z)
def Approx (T : Family) := ∀ x y z, T x → T y → T z →
  ∀ l, Agree (gave l) (maj x y z) → Allows T (gave l)

variable {T : Family} {A : Test} {l : Tests}

theorem always (a : Allows T A) : Compatible T A := by
  obtain ⟨x,t,p⟩ := a
  exact fun i u j v b c => ⟨x,t,p i u b,p j v c⟩

theorem shrink (a : Compatible T A) (h : ∀ i b, gave l i b → A i b) :
    Compatible T (gave l) := fun i u j v p q => a i u j v (h _ _ p) (h _ _ q)

theorem two (x y z : Bits) (i : Nat) :
    let v := maj x y z i
    (x i=v ∧ y i=v) ∨ (y i=v ∧ z i=v) ∨ (x i=v ∧ z i=v) := by
  simp only [maj]
  cases x i <;> cases y i <;> cases z i <;> decide

theorem majorityPairs {x y z : Bits} (a : T x) (b : T y) (c : T z)
    (p : Agree A (maj x y z)) : Compatible T A := by
  intro i u j v r s
  rw [← p _ _ r,← p _ _ s]
  rcases two x y z i with ⟨h,k⟩|⟨h,k⟩|⟨h,k⟩ <;>
    rcases two x y z j with ⟨m,n⟩|⟨m,n⟩|⟨m,n⟩ <;>
    first | exact ⟨x,a,by assumption,by assumption⟩
          | exact ⟨y,b,by assumption,by assumption⟩
          | exact ⟨z,c,by assumption,by assumption⟩

theorem vote (x y z : Bits) (i : Nat) (b : Bool)
    (a : (x i=b ∧ y i=b) ∨ (y i=b ∧ z i=b) ∨ (x i=b ∧ z i=b)) :
    maj x y z i=b := by
  unfold maj
  rcases a with ⟨a,c⟩|⟨a,c⟩|⟨a,c⟩ <;> rw [a,c] <;> cases b <;> simp

#print axioms majorityPairs
end Residue
end CutModel
