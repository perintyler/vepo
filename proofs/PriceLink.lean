import ChoicePrice
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w : Word} {x y i j k B : Nat}

def EqualAt (H : Row) (u v : Word) (i j : Nat) :=
  cost H u i + cost H v j = cost H v i + cost H u j

theorem equalTrans {z : Nat} (a : EqualAt H u v i j) (b : EqualAt H u v j z) :
    EqualAt H u v i z := by unfold EqualAt at *;omega

theorem pure (h : Bound I H B) (t : Raw H I u v Simple)
    (o : Over I w) (c : Nat) : Picks H (u++w) c ↔ Picks H (v++w) c := by
  have a : Simple Prefix.empty := ⟨(emptyLegal (n:=0) I).2.2,
    [],by simp,fun _ f => False.elim f⟩
  have e := t _ (emptyLegal (n:=0) I).1 (emptyApart h) a w (fun _ m => .inl (o _ m)) c
  rwa [bare] at e

theorem test (h : Bound I H B) (t : Raw H I u v Simple)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (o : Over I w) (ix : I x) (iy : I y)
    (p : Picks H (u++x::w) i) (q : Picks H (u++y::w) j)
    (ne : i ≠ j) (k : Nat) :
    Before (cost H (x::(u++w)) i+k) i (cost H (y::(u++w)) j) j ↔
    Before (cost H (x::(v++w)) i+k) i (cost H (y::(v++w)) j) j := by
  have pv := (pure h t (w:=x::w) (by simp [Over,ix];exact o) _).mp p
  have qv := (pure h t (w:=y::w) (by simp [Over,iy];exact o) _).mp q
  have ao : Over I (u++w) := by
    intro z m
    exact (List.mem_append.mp m).elim (a z) (o z)
  have bo : Over I (v++w) := by
    intro z m
    exact (List.mem_append.mp m).elim (b z) (o z)
  have sub : Over (fun z => I z ∨ (ramp B x y k).fresh z) ((B+k)::w) := by
    intro z m
    rcases List.mem_cons.mp m with rfl|r
    · exact .inr ⟨by omega,Nat.le_refl _⟩
    exact .inl (o _ r)
  have e := t _ (permitted ix iy B k).1 (Residual.apart h) (permitted ix iy B k).2 _ sub i
  rw [← price h ix iy ao (by simp;omega) ((permPick List.perm_middle).mp p)
    ((permPick List.perm_middle).mp q) ne k,
    ← price h ix iy bo (by simp;omega) ((permPick List.perm_middle).mp pv)
    ((permPick List.perm_middle).mp qv) ne k]
  exact (permPick List.perm_middle).symm.trans (e.trans (permPick List.perm_middle))

theorem adjacent (h : Bound I H B) (t : Raw H I u v Simple)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (o : Over I w) (ix : I x) (iy : I y)
    (p : Picks H (u++x::w) i) (q : Picks H (u++y::w) j) :
    EqualAt H u v i j := by
  by_cases ne : i=j
  · subst j;unfold EqualAt;omega
  have e := gap ne (test h t a b l g o ix iy p q ne)
    (test h t a b l g o iy ix q p (Ne.symm ne))
  have cons (z c : Nat) (u : Word) :
      cost H (z::(u++w)) c = dist H z c + (cost H u c + cost H w c) := by
    rw [← added]
    rfl
  simp only [cons] at e
  unfold EqualAt
  omega

#print axioms adjacent
end Residual
end Envelope
