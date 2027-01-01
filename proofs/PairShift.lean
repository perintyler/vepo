import Relative
namespace Envelope
namespace Prefix
open Copies MaxKey
variable {I : Nat → Prop} {H : Row} {u : Word} {x y c B n : Nat}

def pair (B x y : Nat) : Extension where
  fresh z := z=B ∨ z=B+1
  parents z := if z=B then [x,y] else [B,y]

theorem allowed (i : I x) (j : I y) (B : Nat) :
    Legal I (pair B x y) ∧ Small 2 (pair B x y) := by
  refine ⟨⟨⟨B+2,fun z a => by change z=B ∨ z=B+1 at a;omega⟩,id,?_⟩,
    ⟨[B,B+1],by simp,fun z m => by simpa [pair] using m⟩,?_⟩
  · rintro z (rfl|rfl) t h
    · simp [pair] at h
      rcases h with rfl|rfl <;> exact .inl (by assumption)
    simp [pair] at h
    rcases h with rfl|rfl
    · exact .inr ⟨.inl rfl,by simp⟩
    exact .inl j
  intro z _
  simp only [pair]
  split <;> simp

theorem separate (h : Bound I H B) (x y : Nat) : Separate I H (pair B x y) := by
  constructor
  · intro z a g
    have := h.visible z a
    change z=B ∨ z=B+1 at g
    omega
  intro z i k p
  have := h.row _ _ _ p
  exact ⟨this.1,fun g => by change i=B ∨ i=B+1 at g;omega⟩

theorem distIs {G : Row} {i : Nat} (p : G i c n) (h : ∀ k, G i c k → n ≤ k) :
    dist G i c = n := by
  have := shortest (show Reach G i c from ⟨_,p⟩)
  exact Nat.le_antisymm (this.2 _ p) (h _ this.1)

theorem direct (h : Bound I H B) (r : UnitRows I H) (i : I x) (j : I y)
    (e : x ≠ y) :
    let P := Path (pair B x y) H
    (P B x 1 ∧ dist P B x=1) ∧ (P B y 1 ∧ dist P B y=1) ∧
    (P (B+1) x 2 ∧ dist P (B+1) x=2) ∧ (P (B+1) y 1 ∧ dist P (B+1) y=1) := by
  let P := Path (pair B x y) H
  have s := separate h x y
  have ax := h.visible _ i
  have ay := h.visible _ j
  have a : P B x 1 := .step (.inl rfl) (by simp [pair]) (.old (r.refl _ i))
  have b : P B y 1 := .step (.inl rfl) (by simp [pair]) (.old (r.refl _ j))
  have d : P (B+1) x 2 := .step (.inr rfl) (by simp [pair]) a
  have f : P (B+1) y 1 := .step (.inr rfl) (by simp [pair]) (.old (r.refl _ j))
  have lo {z c k} (t : (pair B x y).fresh z) (l : c < B) (p : P z c k) : 1 ≤ k := by
    have g : z=B ∨ z=B+1 := t
    rcases (branch s t).mp p with w|⟨_,_,_,_,_⟩ <;> omega
  refine ⟨⟨a,distIs a (fun _ => lo (.inl rfl) ax)⟩,
    ⟨b,distIs b (fun _ => lo (.inl rfl) ay)⟩,⟨d,distIs d ?_⟩,
    f,distIs f (fun _ => lo (.inr rfl) ay)⟩
  intro k w
  rw [branch s (.inr rfl)] at w
  simp [pair] at w
  rcases w with z|⟨t,p,l⟩|⟨t,p,l⟩
  · omega
  · have := lo (.inl rfl) ax p
    omega
  have u := (fromOld s j).mp p
  have : t ≠ 0 := fun z => e (r.zero _ _ (z ▸ u)).symm
  omega

theorem outsidePair (h : Bound I H B) (r : UnitRows I H) (i : I x) (j : I y)
    (l : c < B) (a : c ≠ x) (b : c ≠ y) (p : Reach (Path (pair B x y) H) B c) :
    2 ≤ dist (Path (pair B x y) H) B c := by
  have s := separate h x y
  have w := (shortest p).1
  rcases (branch s (.inl rfl)).mp w with t|⟨z,m,k,u,eq⟩
  · omega
  simp [pair] at m
  rcases m with rfl|rfl
  · have : k ≠ 0 := fun z => a (r.zero _ _ (z ▸ (fromOld s i).mp u)).symm
    omega
  have : k ≠ 0 := fun z => b (r.zero _ _ (z ▸ (fromOld s j).mp u)).symm
  omega

#print axioms direct
#print axioms outsidePair
end Prefix
end Envelope
