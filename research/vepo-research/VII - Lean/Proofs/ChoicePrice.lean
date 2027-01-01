import ChoiceRamp
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w : Word} {x y i j n k c B : Nat}

theorem splitChoice (h : Bound I H B) (ix : I x) (iy : I y)
    (o : Over I w) (l : 2 ≤ w.length) :
    Sum (Path (ramp B x y k) H) ((B+k)::w) c n ↔
    (∃ m, Sum H (x::w) c m ∧ n=m+k+1) ∨ (∃ m, Sum H (y::w) c m ∧ n=m+1) := by
  have s : Separate I H (ramp B x y k) := Residual.apart h
  constructor
  · rintro ⟨a,b,p,q,rfl⟩
    have t := (oldSum s o).mp q
    obtain ⟨z,m⟩ := List.exists_mem_of_ne_nil w (by intro eq;subst w;simp at l)
    obtain ⟨_,e⟩ := common t z m
    rcases (choice h ix iy (h.row _ _ _ e).2).mp p with ⟨i,g,rfl⟩|⟨i,g,rfl⟩
    · exact .inl ⟨_,⟨i,b,g,t,rfl⟩,by omega⟩
    exact .inr ⟨_,⟨i,b,g,t,rfl⟩,by omega⟩
  rintro (⟨_,⟨i,b,g,t,rfl⟩,rfl⟩|⟨_,⟨i,b,g,t,rfl⟩,rfl⟩)
  · exact ⟨_,b,(choice h ix iy (h.row _ _ _ g).2).mpr (.inl ⟨i,g,rfl⟩),
      (oldSum s o).mpr t,by omega⟩
  exact ⟨_,b,(choice h ix iy (h.row _ _ _ g).2).mpr (.inr ⟨i,g,rfl⟩),
    (oldSum s o).mpr t,by omega⟩

theorem price (h : Bound I H B) (ix : I x) (iy : I y)
    (o : Over I w) (l : 2 ≤ w.length) (a : Picks H (x::w) i) (b : Picks H (y::w) j)
    (ne : i ≠ j) (k : Nat) :
    Picks (Path (ramp B x y k) H) ((B+k)::w) i ↔
    Before (cost H (x::w) i + k) i (cost H (y::w) j) j := by
  have sx := rawCost a
  have sy := rawCost b
  have tx := (splitChoice (c:=i) (k:=k) h ix iy o l).mpr (.inl ⟨_,sx.1,rfl⟩)
  have ty := (splitChoice (c:=j) (k:=k) h ix iy o l).mpr (.inr ⟨_,sy.1,rfl⟩)
  constructor
  · rintro ⟨_,n,t,q⟩
    have z := q _ _ ty
    rcases (splitChoice h ix iy o l).mp t with ⟨_,g,rfl⟩|⟨_,g,rfl⟩
    · have := sx.2 _ _ g
      unfold Before at *
      omega
    have := sy.2 _ _ g
    unfold Before at *
    omega
  intro cmp
  refine ⟨by simp;omega,_,tx,?_⟩
  intro c n t
  rcases (splitChoice h ix iy o l).mp t with ⟨_,g,rfl⟩|⟨_,g,rfl⟩
  · have := sx.2 _ _ g
    unfold Before at *
    omega
  have := sy.2 _ _ g
  unfold Before at *
  omega

theorem oriented {a b c d : Nat} (lt : i < j)
    (f : ∀ k, Before (a+k) i b j ↔ Before (c+k) i d j)
    (g : ∀ k, Before (b+k) j a i ↔ Before (d+k) j c i) :
    a+d=c+b := by
  have t := f 0
  by_cases e : a ≤ b
  · have p := f (b-a)
    have q := f (d-c)
    unfold Before at *
    omega
  have p := g (a-b)
  have q := g (c-d)
  unfold Before at *
  omega

theorem gap {a b c d : Nat} (ne : i ≠ j)
    (f : ∀ k, Before (a+k) i b j ↔ Before (c+k) i d j)
    (g : ∀ k, Before (b+k) j a i ↔ Before (d+k) j c i) :
    a+d=c+b := by
  rcases Nat.lt_or_gt_of_ne ne with h|h
  · exact oriented h f g
  have := oriented h g f
  omega

#print axioms price
#print axioms gap
end Residual
end Envelope
