import RankedScore
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Prune Attached Routed
variable {H : Row}

abbrev Total (I : Nat → Prop) (B i a b T k c n : Nat) :=
  Sum (Path (bridge a b T k) (row I B i)) (tipsAt T k) c n

theorem alternatives (h : Below I B) (ia : I a) (ib : I b) (ne : a≠b)
    (u : B≤T) (v : World I B i) (p : Total I B i a b T k c n) :
    (c=a ∧ n=k+3) ∨ (c=i ∧ i<B ∧ 5≤n) := by
  have z := low ia ib u (bounded h) p
  have r := (scores (bounded h) ia ib u z).mp p
  have ai : i≠a := fun t => v.2 (t.symm ▸ ia)
  have bi : i≠b := fun t => v.2 (t.symm ▸ ib)
  simp only [row] at r
  grind

theorem visibleTotal (h : Below I B) (ia : I a) (ib : I b) (u : B≤T) :
    Total I B i a b T k a (k+3) := by
  apply (scores (bounded h) ia ib u (h _ ia)).mpr
  have z : row I B i a a 0 := ⟨ia,.inl ⟨rfl,rfl⟩⟩
  exact ⟨0,z,.inr ⟨0,z,by omega⟩⟩

theorem hiddenTotal (h : Below I B) (ia : I a) (ib : I b) (u : B≤T) (v : i<B) :
    Total I B i a b T k i 5 := by
  apply (scores (bounded h) ia ib u v).mpr
  exact ⟨1,⟨ia,.inr ⟨v,rfl,rfl⟩⟩,.inl ⟨1,⟨ib,.inr ⟨v,rfl,rfl⟩⟩,rfl⟩⟩

theorem winner (h : Below I B) (ia : I a) (ib : I b) (ne : a≠b)
    (u : B≤T) (v : World I B i) :
    Picks (Path (bridge a b T k) (row I B i)) (tipsAt T k) a ↔
      (i=B ∨ Before (k+3) a 5 i) := by
  have ai : i≠a := fun t => v.2 (t.symm ▸ ia)
  constructor
  · rintro ⟨_,n,t,g⟩
    have := alternatives h ia ib ne u v t
    have : n=k+3 := by omega
    subst n
    rcases Nat.eq_or_lt_of_le v.1 with e|w
    · exact .inl e
    exact .inr (g _ _ (hiddenTotal h ia ib u w))
  intro r
  refine ⟨by simp [tipsAt],_,visibleTotal h ia ib u,?_⟩
  intro c n p
  have := alternatives h ia ib ne u v p
  unfold Before at *
  omega

theorem root (h : Below I B) (ia : I a) (ib : I b) (ne : a≠b)
    (u : B≤T) (v : World I B i) (s : ¬I c) (o : c<B) :
    Picks (Path (bridge a b T 3) (row I B i)) (tipsAt T 3) c ↔ i=c := by
  constructor
  · rintro ⟨_,_,p,_⟩
    have ca : c≠a := fun t => s (t.symm ▸ ia)
    have := alternatives h ia ib ne u v p
    omega
  rintro rfl
  refine ⟨by simp [tipsAt],5,hiddenTotal h ia ib u o,?_⟩
  intro d m p
  have := alternatives h ia ib ne u v p
  unfold Before
  omega

#print axioms winner
#print axioms root
end RankedFork
end Envelope
