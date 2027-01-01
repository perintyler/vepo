import ReturnPrice
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

def restricted (ids : Word) (i h T : Nat) (es : Edges) :=
  allowed ids i h T es ∧ quiet ids es i

theorem quietPrice (s : Space ids B i h z j) (l : B≤T) :
    (∃ r : ForkDual.Sense ids T, decideOn (restricted ids i h T) r B i ∧ withinBudget r.ask n) ↔
      minimumLength ids i (ForkSlots.capacity ids h T)≤n := by
  constructor
  · rintro ⟨r,p,w⟩
    exact (ForkSkew.price s l).1.mp ⟨r,fun _ a => p _ (includes a),w⟩
  intro b
  obtain ⟨r,f,d,g⟩ := template (shrink s.toDomain l) l (restricted ids i h T)
    fun _ p => ⟨p.1.2,(eitherBound s.toDomain l p.1).2 p.2⟩
  exact ⟨r,f,Nat.le_of_eq d,g ▸ b⟩

def surcharge (ids : Word) (i c : Nat) :=
  if c<ids.length then 0 else if c=ids.length then (later ids i).length else ids.length

theorem difference : minimumLength ids i (k+1)=minimumLength ids i k+surcharge ids i k := by
  unfold minimumLength surcharge
  rcases Nat.lt_trichotomy k ids.length with e|e|e
  · rw [ite_eq_right (show ¬ids.length<k+1 by omega),ite_eq_right (show ¬ids.length<k by omega),ite_eq_left e]
    omega
  · subst k
    simp [Nat.mul_two];omega
  rw [ite_eq_left (show ids.length<k+1 by omega),ite_eq_left e,ite_eq_right (show ¬k<ids.length by omega),
    ite_eq_right (show k≠ids.length by omega),show k+1-ids.length=k-ids.length+1 by omega,Nat.mul_succ]
  omega

#print axioms quietPrice
#print axioms difference
end ForkReturn
end Envelope
