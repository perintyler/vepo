import LossCompare
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

def cut (i : Nat) (w : Word) : Conformance.Test := ⟨w,i,w.length⟩

theorem gate (s : UnitRows I H) (o : Over I w) (v : ¬I i) :
    Conformance.Pass H (cut i w) ↔ Best H w i w.length := by
  constructor
  · rintro ⟨m,b,e⟩
    have l := (ones s o v b.1).1
    change m≤w.length at e
    rwa [Nat.le_antisymm e l] at b
  exact fun b => ⟨_,b,Nat.le_refl _⟩

theorem bit (o : Over (visible ids) w) (t : 2≤w.length) (v : i∉ids) :
    Panel.bit es (cut i w)=true ↔ Best (expose ids es) w i w.length := by
  rw [Panel.bitLaw (r:=cut i w) o,gate unit o v]
  exact and_iff_left t

theorem reference (o : Over (visible ids) w) (p : Mixed w) (t : 2≤w.length)
    (v : i∉ids) (r : i<b) :
    Panel.bit es (cut i w)=true ↔ ForkLoss.read ids es w=ForkLoss.read ids (graph ids b i) w := by
  rw [bit o t v]
  have f : ForkLoss.read ids (graph ids b i) w=some (i,w.length) := by
    rw [ForkLoss.read,ite_eq_left (ForkLoss.legal.mpr ⟨o,t⟩),outcomeLaw o t,
      model ⟨Nat.le_of_lt r,v⟩]
    exact modelWins v r o p
  rw [f,ForkLoss.read,ite_eq_left (ForkLoss.legal.mpr ⟨o,t⟩),outcomeLaw o t]

#print axioms gate
#print axioms reference
end ForkGate
end Envelope
