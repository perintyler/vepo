import CutCached
namespace CutModel
namespace Cached

/- A unit is one leaf (initial ID) lookup in literal evaluation of a nested
   fuse expression. Endpoints and repeated arguments are evaluated afresh. -/
def literal : List Equation → Nat → Nat × Nat
  | [],i => (i,1)
  | e::es,i =>
    let x := literal es i
    let y := literal es e.j
    let z := literal es (if x.1=y.1 then e.i else i)
    (z.1,x.2+y.2+z.2)

def direct : List Equation → State
  | [] => ⟨id,Flow.probe⟩
  | e::es => fuse (direct es) e

theorem literalLaw (es : List Equation) (i : Nat) :
    literal es i=((direct es).id i,3^es.length) := by
  induction es generalizing i with
  | nil => rfl
  | cons e es ih =>
    rw [literal]
    simp only [ih,direct,fuse,List.length_cons,Nat.pow_succ]
    split <;> simp <;> omega

def measured : Book → Nat → Label × Nat
  | [],i => ((i,false),1)
  | b::bs,i =>
    let t := measured bs i
    (applyOne b t.1,t.2+1)

theorem measuredLaw (bs : Book) (i : Nat) :
    measured bs i=(lookup bs i,bs.length+1) := by
  induction bs with
  | nil => rfl
  | cons b bs ih => rw [measured,ih];rfl

theorem size {es : List Equation} {bs : Book} (a : build es=some bs) : bs.length≤es.length := by
  induction es generalizing bs with
  | nil =>
    cases a
    exact Nat.le_refl _
  | cons e es ih =>
    rw [build] at a
    obtain ⟨cs,b,c⟩ := Option.bind_eq_some_iff.mp a
    specialize ih b
    simp only [join] at c
    split at c
    · split at c
      · contradiction
      cases c
      simp
      omega
    cases c
    simp [ih]

theorem unitBound {es : List Equation} {bs : Book} (a : build es=some bs) (i : Nat) :
    (measured bs i).2≤es.length+1 := by
  rw [measuredLaw]
  exact Nat.succ_le_succ (size a)

#print axioms literalLaw
#print axioms unitBound
end Cached
end CutModel
