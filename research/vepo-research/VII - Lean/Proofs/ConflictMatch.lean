import ConflictRealize
namespace Envelope
namespace Conflicts
namespace Matching
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}
open Classes (delete rest)

inductive Pairs (E : Nat → Nat → Prop) (D : Nat → Prop) : Word → Nat → Prop
  | stop {xs : Word} : Pairs E D xs 0
  | step {xs : Word} {i j n : Nat} :
      i ∈ xs → j ∈ xs → i≠j → ¬D i → ¬D j → ¬E i j → ¬E j i →
      Pairs E D (delete xs i j) n → Pairs E D xs (n+1)

open Classical in
noncomputable def flag (D : Nat → Prop) (i : Nat) := decide (D i)
noncomputable def forced (D : Nat → Prop) (xs : Word) := (xs.filter (flag D)).length

theorem fixed (d : xs.Nodup) (x : i∈xs) (y : j∈xs) (z : i≠j)
    (a : ¬D i) (b : ¬D j) : forced D (delete xs i j)=forced D xs := by
  have v := d.mem_erase_iff.mpr ⟨Ne.symm z,y⟩
  have h : xs.Perm (i::j::delete xs i j) :=
    (List.perm_cons_erase x).trans ((List.perm_cons_erase v).cons i)
  unfold forced
  rw [(h.filter (flag D)).length_eq]
  simp [flag,a,b]

theorem cap (p : Pairs E D xs n) (d : xs.Nodup) : 2*n+forced D xs ≤ xs.length := by
  induction p with
  | @stop xs => simpa [forced] using List.length_filter_le (flag D) xs
  | step x y z a b _ _ _ ih =>
    have t := ih ((d.erase _).erase _)
    rw [fixed d x y z a b] at t
    have := Classes.length d x y z
    omega

def price (n h p : Nat) :=
  max (max ((n+h+1)/2) ((2*n-p+2)/3)) (if h=0 then 0 else 2)

theorem maximum (E : Nat → Nat → Prop) (D : Nat → Prop) (d : xs.Nodup) :
    ∃ p, Pairs E D xs p ∧ ∀ q, Pairs E D xs q → q≤p := by
  obtain ⟨_,⟨p,t,rfl⟩,b⟩ := least (p:=fun k => ∃ p, Pairs E D xs p ∧ xs.length-p=k)
    ⟨_,0,.stop,rfl⟩
  refine ⟨p,t,fun q h => ?_⟩
  have := cap t d
  have := cap h d
  have := b _ ⟨q,h,rfl⟩
  omega

#print axioms maximum
end Matching
end Conflicts
end Envelope
