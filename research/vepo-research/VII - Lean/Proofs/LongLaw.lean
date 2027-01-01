import LongPrice
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}

theorem wins (a : 2 ≤ d) (o : Over (· < d) w) (f : Forced k d w) :
    Picks (row k d) w (2*d) := by
  have p := occurs f 0 (by omega)
  have q := occurs f 1 (by omega)
  have l := Nat.le_trans a (Nat.le_trans (growMass k d) (forcedSize f))
  refine (pick l).mpr ⟨fun _ y => ⟨_,(star (o _ y)).mpr rfl⟩,?_⟩
  intro c h
  obtain ⟨_,_,e⟩ := h 0 p
  rcases e with ⟨rfl,_⟩|⟨rfl,_⟩|⟨j,b,rfl,_⟩
  · obtain ⟨_,_,(⟨_,_⟩|⟨_,_⟩|⟨_,_,_,_⟩)⟩ := h 1 q <;> omega
  · exact .inr ⟨rfl,Nat.le_refl _⟩
  have := f j b
  have := difference (k:=k) o b
  left;omega

theorem shape (a : 2 ≤ d) (o : Over (· < d) w) :
    Picks (row k d) w (2*d) ↔ Forced k d w :=
  ⟨necessary o,wins a o⟩

theorem witness (k : Nat) (a : 2 ≤ d) :
    Over (· < d) (seed k d) ∧ (seed k d).length = mass k d ∧
    Picks (row k d) (seed k d) (2*d) ∧ ¬ Picks (dropped k d) (seed k d) (2*d) := by
  refine ⟨seedOver k d,seedSize k d,wins a (seedOver k d) (seedForced k d),?_⟩
  rintro ⟨l,n,h⟩
  have e : seed k d ≠ [] := by intro t;simp [t] at l
  exact ((kept (K:=fun i => i ≠ 2*d) e).mp h.1).1 rfl

theorem tight (a : 2 ≤ d) :
    ExactTo (· < d) (row k d) (dropped k d) m ↔ m < mass k d := by
  constructor
  · intro t
    obtain ⟨o,e,⟨l,n,p⟩,q⟩ := witness k a
    exact Nat.lt_of_not_ge (fun g => q ⟨l,n,(t _ o l (by omega) _ _).mp p⟩)
  intro lt w o l t
  apply (minimal (H:=row k d) (K:=fun i => i ≠ 2*d)
    (fun v => Over (· < d) v ∧ v.length ≤ m)).mpr _ w ⟨o,t⟩ l
  rintro v ⟨b,h⟩ i p rfl
  have := forcedSize (necessary b p)
  omega

theorem sameReach (k d : Nat) : Leaves.ReachEq (· < d) (row k d) (dropped k d) := by
  intro x y _ iy
  exact ⟨fun ⟨n,t⟩ => ⟨n,by omega,t⟩,fun ⟨n,t⟩ => ⟨n,t.2⟩⟩

theorem sharp (a : 2 ≤ d) : SameTo (· < d) (row k d) (dropped k d) m ↔ m < mass k d := by
  constructor
  · intro h
    by_cases l : 2 ≤ m
    · exact (tight a).mp (((boundedLaw (cap k d) (otherCap k d) l).mp h).2)
    have := growMass k d
    omega
  exact fun b => sufficesTo (sameReach k d) ((tight a).mpr b)

theorem three (a : 2 ≤ d) :
    SameTo (· < d) (row 1 d) (dropped 1 d) m ↔ m < 2^d-1 := by
  rw [sharp a,← powerMass]
  omega

#print axioms shape
#print axioms sharp
#print axioms three
end Length
end Envelope
