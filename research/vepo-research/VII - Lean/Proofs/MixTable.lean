import MixCommon
namespace Envelope
namespace Mixture
open Cells Copies
variable {I : Nat → Prop} {H G A : Row} {j x n m p q B : Nat} {w : Word}
open Winners Guarded
variable {T U : Table} {ids ts : Word} {f : Query}

def up (n d : Nat) := (n+d-1)/d

theorem upLaw {d : Nat} (l : 0<d) : up n d ≤ m ↔ n ≤ d*m := by
  rw [up,← Nat.lt_succ_iff,Nat.div_lt_iff_lt_mul l,Nat.succ_mul,Nat.mul_comm m d]
  omega

def blend (p q : Nat) (T U : Table) : Table := fun x j => do
  let a ← T x j
  let b ← U x j
  return up (p*a+q*b) (p+q)

theorem reachLaw (h : Valid H I T) (g : Valid G I U) (l : 0<p+q) (o : I x) :
    (blend p q T U x j).isSome = true ↔ Reach (ceiling p q H G) x j := by
  have z : Reach (ceiling p q H G) x j ↔ Reach H x j ∧ Reach G x j :=
    ⟨fun ⟨_,t,u,_⟩ => ⟨t,u⟩,fun ⟨t,u⟩ => present l t u⟩
  rw [z,← h.reached _ o,← g.reached _ o]
  cases a : T x j <;> cases b : U x j <;> simp [blend,a,b]

theorem blendLaw (h : Valid H I T) (g : Valid G I U) (l : 0<p+q) :
    Valid (ceiling p q H G) I (blend p q T U) := by
  refine ⟨fun _ o _ => reachLaw h g l o,?_⟩
  intro x o j r
  obtain ⟨⟨t,u,b⟩,y⟩ := shortest r
  have e := (h.reached x o j).mpr t
  have a := (g.reached x o j).mpr u
  have z := h.costed x o j t
  have v := g.costed x o j u
  have eq : (blend p q T U x j).getD 0 = up (weight p q H G x j) (p+q) := by
    unfold weight
    rw [← z,← v]
    cases h₁ : T x j <;> cases h₂ : U x j <;> simp_all [blend]
  rw [eq]
  exact Nat.le_antisymm ((upLaw l).mpr b) (y _ ⟨t,u,(upLaw l).mp (Nat.le_refl _)⟩)

def test (f : Query) (T U : Table) (ids ts : Word) (p q : Nat) :=
  ts.all fun j => (activeInputs f T ids ts j).all fun x =>
    (p*(T x j).getD 0 + q*(U x j).getD 0) % (p+q) == 0

theorem testLaw (c : Correct f) (h : Valid H I T) (g : Valid G I U)
    (r : Listed I H ids ts) (e : Pure I H G) :
    test f T U ids ts p q = true ↔ Divides I p q H G := by
  have z (x j) (u : Used I H x j) :
      p*(T x j).getD 0 + q*(U x j).getD 0 = weight p q H G x j := by
    rw [h.costed _ (visible u) _ (reached u),
        g.costed _ (visible u) _ (reached ((invariant e).mp u))]
    rfl
  simp only [test,List.all_eq_true,beq_iff_eq,usedLaw c h r]
  constructor
  · intro t x j u
    obtain ⟨w,o,_,a⟩ := id u
    have y := r.covers _ o a.1 _ ((pick a.1).mp a).1
    rw [Nat.dvd_iff_mod_eq_zero,← z _ _ u]
    exact t j y x u
  intro t j _ x u
  rw [z x j u]
  exact Nat.mod_eq_zero_of_dvd (t _ _ u)

#print axioms blendLaw
#print axioms testLaw
end Mixture
end Envelope
