import Reduction
namespace Envelope
namespace Leaves
open Prune
variable {I : Nat → Prop} {B k : Nat} {H G : Row} {p q : Paint}
  {permit : Paint → Prop} {x y : Nat}

def bud (B x : Nat) := grow empty B [x]

theorem baseRoom (I : Nat → Prop) (B : Nat) : Room I empty B B :=
  ⟨⟨⟨0,fun _ f => False.elim f⟩,id,fun _ f => False.elim f⟩,
    fun _ f => False.elim f, Nat.le_refl _,fun _ f => False.elim f⟩

theorem oldBud (h : Bound I H B) (iy : I y) {n c} :
    Path (bud B x) H y c n ↔ H y c n := by
  rw [bud,stay (baseRoom I B) h (Or.inl iy),noPath]

theorem stepBud (h : Bound I H B) (ix : I x) {n c} :
    Path (bud B x) H B c n ↔ (c=B ∧ n=0) ∨ ∃ a, H x c a ∧ n=a+1 := by
  have a := tipPath (w:=[x]) (c:=c) (n:=n) (i:=0) (baseRoom I B) h
    (by simp [Over,Vis,ix]) (by simp)
  rw [noPath] at a
  exact a

open Classical in
theorem cut (h : Bound I H B) (ix : I x) (iy : I y) :
    maxima (Path (bud B x) H) [B,y] = if _ : Reach H x y then [B] else [B,y] := by
  classical
  have ne : B ≠ y := by have := h.visible _ iy; omega
  have a : ¬ Reach (Path (bud B x) H) y B := by
    rintro ⟨n,t⟩
    have := (h.row _ _ _ ((oldBud h iy).mp t)).2
    omega
  have b : Reach (Path (bud B x) H) B y ↔ Reach H x y := by
    constructor
    · rintro ⟨n,t⟩
      rcases (stepBud h ix).mp t with p|⟨m,g,_⟩
      · exact False.elim (ne p.1.symm)
      · exact ⟨m,g⟩
    · rintro ⟨m,g⟩
      exact ⟨m+1,(stepBud h ix).mpr (Or.inr ⟨m,g,rfl⟩)⟩
  unfold maxima
  rw [noDup (by simp [ne])]
  by_cases r : Reach H x y <;> simp [a,b,ne,Ne.symm ne,r]

theorem necessary (h : Bound I H B) (g : Bound I G B) (cap : 1 ≤ k)
    (diag : ∀ y, I y → Reach H y y) (nonempty : ∃ f, permit f)
    (s : Suite I B k H G p q permit maxima)
    (ix : I x) (iy : I y) (t : Reach H x y) : Reach G x y := by
  obtain ⟨f,u⟩ := nonempty
  have l : Legal I (bud B x) :=
    legalGrow (baseRoom I B) (by simp [Over,Vis,ix])
  have a : Late B (bud B x) := lateGrow (baseRoom I B)
  have d : Narrow (bud B x) k :=
    narrowGrow (baseRoom I B) (fun _ m => False.elim m) cap
  have o : Over (Vis I (bud B x)) [B,y] := by
    simp [Over,Vis,bud,grow,iy]
  obtain ⟨j,v⟩ := t
  obtain ⟨i,w⟩ := diag _ iy
  have z : Sum (Path (bud B x) H) [B,y] y (j+1+i) :=
    ⟨j+1,i,(stepBud h ix).mpr (Or.inr ⟨j,v,rfl⟩),⟨i,0,.old w,rfl,rfl⟩,rfl⟩
  obtain ⟨c,n,b⟩ := attain z
  have rawTest := recoverRaw h g cap s _ l a d f u _ o (tint B p f c)
  have rgt := rawTest.mp ⟨c,⟨by simp [raw],n,b⟩,rfl⟩
  have reduced := s _ l a d f u _ o (tint B p f c)
  apply Classical.byContradiction; intro ng
  rw [cut h ix iy,cut g ix iy,dite_eq_left (show Reach H x y from ⟨j,v⟩),dite_eq_right ng] at reduced
  obtain ⟨_,⟨len,_⟩,_⟩ := reduced.mpr rgt
  simp at len

theorem exactCriterion (h : Bound I H B) (g : Bound I G B) (cap : 1 ≤ k)
    (dh : ∀ y, I y → Reach H y y) (dg : ∀ y, I y → Reach G y y)
    (nonempty : ∃ f, permit f) :
    Suite I B k H G p q permit maxima ↔
      Suite I B k H G p q permit raw ∧ ReachEq I H G := by
  refine ⟨fun s => ⟨recoverRaw h g cap s,?_⟩,fun t => reduceWith h g t.2 t.1⟩
  have rev : Suite I B k G H q p permit maxima :=
    fun E l a d f u w o b => (s E l a d f u w o b).symm
  intro x y i j
  exact ⟨necessary h g cap dh nonempty s i j,necessary g h cap dg nonempty rev i j⟩

#print axioms exactCriterion
end Leaves
end Envelope
