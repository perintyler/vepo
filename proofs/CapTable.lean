import CapGuard
namespace Envelope
namespace Capping
open Copies Cells
variable {H G A : Row} {I : Nat → Prop} {w u : Word} {n j d : Nat}
open Winners Edits Duel.Data Atomic
variable {ids ts : Word} {T U V : Table} {B k x : Nat} {C : Nat → Nat → Nat}

def clip (C : Nat → Nat → Nat) (T : Table) : Table :=
  fun i j => (T i j).map (fun a => min a (C i j))

def Accept (ids ts : Word) (T : Table) (C : Nat → Nat → Nat) :=
  ∀ i j d, Mark ids ts T (i,d) →
    Before (dist (row ids ts T) i d) d (C i j) j

theorem clipLaw : row ids ts (clip C T) x j n ↔
    ∃ m, row ids ts T x j m ∧ n = min m (C x j) := by
  cases z : T x j <;> simp [row,Duel.Data.restrict,clip,z] <;> grind

theorem clipSame (a : Edits.Same ids ts T U) (b : Accept ids ts T C) :
    Edits.Same ids ts T (clip C U) := by
  obtain ⟨r,f⟩ := law.mp a
  apply law.mpr
  constructor
  · intro i j m l
    rw [r i j m l]
    simp only [Reach,clipLaw]
    exact ⟨fun ⟨m,p⟩ => ⟨_,m,p,rfl⟩,fun ⟨_,m,p,_⟩ => ⟨m,p⟩⟩
  apply safe f
  · intro i _ j n h
    obtain ⟨z,y,rfl⟩ := clipLaw.mp h
    have t := (shortest ⟨_,y⟩).2 _ y
    refine ⟨⟨_,y⟩,?_⟩
    by_cases e : z ≤ C i j
    · exact .inl (by omega)
    rw [Nat.min_eq_right (by omega)]
    exact .inr (b i j)
  intro i _ j n h
  exact ⟨_,clipLaw.mpr ⟨n,h,rfl⟩,Nat.min_le_left _ _⟩

def Small (ids ts : Word) (B : Nat) (T : Table) :=
  ∀ x j n, row ids ts T x j n → n ≤ B

def cap (B : Nat) := clip (fun _ _ => B)

theorem bounded (ids ts B T) : Small ids ts B (cap B T) := by
  intro x j n h
  obtain ⟨m,_,rfl⟩ := clipLaw.mp h
  exact Nat.min_le_right _ _

theorem fixed (h : Small ids ts B T) : Agree ids ts T (cap B T) := by
  rintro ⟨i,j⟩ ⟨a,b⟩
  change i ∈ ids at a
  change j ∈ ts at b
  cases z : T i j with
  | none => simp [Edits.get,cap,clip,z]
  | some m =>
    have l := h i j m (by simp [row,Duel.Data.restrict,a,b,z])
    simp [Edits.get,cap,clip,z,Nat.min_eq_left l]

theorem uniform (a : Edits.Same ids ts T U) (h : Small ids ts B T) :
    Edits.Same ids ts T (cap (B+1) U) := by
  refine clipSame a (fun i j d m => Or.inl ?_)
  exact Nat.lt_succ_of_le (h i d _ (shortest (reached m)).1)

theorem narrow (C : Nat → Nat → Nat) (ids ts : Word) (T U : Table) :
    hamming ids ts (clip C T) (clip C U) ≤ hamming ids ts T U := by
  apply (distinct _).length_le_of_subset
  intro c e
  obtain ⟨i,n⟩ := diffLaw.mp e
  refine diffLaw.mpr ⟨i,fun h => n ?_⟩
  unfold Edits.get at *
  simp [clip,h]

#print axioms clipSame
#print axioms uniform
#print axioms narrow
end Capping
end Envelope
