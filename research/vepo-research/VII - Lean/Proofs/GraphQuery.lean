import ScalarOptimum
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

def N (m : Nat) := m+3
def vis (m x : Nat) := x < N m
def source (m x : Nat) := if x=m+2 then 0 else x
def hub (m x : Nat) := N m+x
def tip (m x : Nat) := 2*N m+x
def sink (m j : Nat) := 3*N m+j

theorem inside (h : vis m x) : Scalar.domain m (source m x) := by
  unfold vis N at h
  unfold Scalar.domain source
  split <;> omega

theorem small (h : Scalar.data m a x j k) : j<N m ∧ k≤2 := by
  obtain ⟨⟨_,g⟩,rfl⟩ := h
  unfold Scalar.A Scalar.B Scalar.privateID at g
  unfold N Scalar.fee
  grind

def row (m a : Nat) : Row := fun x c n =>
  vis m x ∧ ((c=x ∧ n=0) ∨ (c=hub m x ∧ n=1) ∨ (c=tip m x ∧ n=2) ∨
    ∃ j k, Scalar.data m a (source m x) j k ∧ c=sink m j ∧ n=k+1)

inductive Arc (m a : Nat) : Nat → Nat → Prop where
  | one {x : Nat} : vis m x → Arc m a x (hub m x)
  | two {x : Nat} : vis m x → Arc m a (hub m x) (tip m x)
  | low {x j : Nat} : vis m x → Scalar.data m a (source m x) j 0 → Arc m a x (sink m j)
  | mid {x j : Nat} : vis m x → Scalar.data m a (source m x) j 1 → Arc m a (hub m x) (sink m j)
  | high {x j : Nat} : vis m x → Scalar.data m a (source m x) j 2 → Arc m a (tip m x) (sink m j)

theorem ranked (e : Arc m a x y) : x<y ∧ y<4*N m := by
  cases e <;> (try rename_i t; have := (small t).1) <;> simp only [vis,hub,tip,sink] at * <;> omega

inductive Route (m a x : Nat) : Nat → Nat → Prop where
  | start : Route m a x x 0
  | step {y z k : Nat} : Route m a x y k → Arc m a y z → Route m a x z (k+1)

theorem leave (l : vis m x) (r : Route m a x y n) : row m a x y n := by
  induction r with
  | start => exact ⟨l,.inl ⟨rfl,rfl⟩⟩
  | step _ e ih =>
    cases e <;> simp only [row,vis,hub,tip,sink] at * <;> grind

theorem paths : row m a x y n ↔ vis m x ∧ Route m a x y n := by
  refine ⟨fun h => ⟨h.1,?_⟩,fun h => leave h.1 h.2⟩
  rcases h with ⟨l,⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨j,k,p,rfl,rfl⟩⟩
  · exact .start
  · exact .step .start (.one l)
  · exact .step (.step .start (.one l)) (.two l)
  have := (small p).2
  rcases (show k=0 ∨ k=1 ∨ k=2 by omega) with rfl|rfl|rfl
  · exact .step .start (.low l p)
  · exact .step (.step .start (.one l)) (.mid l p)
  exact .step (.step (.step .start (.one l)) (.two l)) (.high l p)

theorem unit (m a) : UnitRows (vis m) (row m a) := by
  constructor
  · exact fun x l => ⟨l,.inl ⟨rfl,rfl⟩⟩
  intro x j h
  unfold row at h
  grind

theorem bounded (m a) : Bound (vis m) (row m a) (4*N m) := by
  constructor
  · unfold vis;intros;omega
  intro x j n h
  refine ⟨h.1,?_⟩
  unfold row vis hub tip sink at h
  rcases h with ⟨_,h|h|h|⟨_,_,p,_,_⟩⟩ <;> (try have := (small p).1) <;> omega

#print axioms paths
#print axioms ranked
end QueryDAG
end Envelope
