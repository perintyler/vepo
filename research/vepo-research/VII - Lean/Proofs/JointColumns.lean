import JointContract
namespace Envelope
namespace JointCost
open QueryDAG Shared
variable {m a b i k : Nat} {R D : Type}
variable (p : Policy m R D)

def Column (a : Nat) (r : R) := p.schedule r = .ready ∧ p.req r a
def Mention (i : Nat) := ∃ r, Column p i r

theorem sameRow (a b : Nat) : rowAt p a = rowAt p b ↔ Column p a = Column p b := by
  constructor
  · intro h
    funext r
    have t := congrFun h r
    rw [decodeRequest,decodeRequest] at t
    unfold Column
    cases e : p.schedule r with
    | failed => simp
    | ready =>
      simp [e,emit] at t
      grind
  intro h
  funext r
  have t := congrFun h r
  unfold Column at t
  rw [decodeRequest,decodeRequest]
  cases e : p.schedule r with
  | failed => rfl
  | ready =>
    simp [e] at t
    rw [t]

theorem complete (a b : Nat) :
    keyAt p a = keyAt p b ↔ rowAt p a = rowAt p b := by
  rw [keyAt,keyAt,← Joint.minimalCode]
  exact ⟨fun h => funext h,fun h => congrFun h⟩

theorem classified (a b : Nat) :
    keyAt p a = keyAt p b ↔ Column p a = Column p b :=
  (complete p a b).trans (sameRow p a b)

theorem empty (r : R) : ¬Column p 0 r :=
  fun z => Nat.lt_irrefl 0 (p.privateOnly _ _ z.2).1

theorem difference (a : Nat) :
    keyAt p a ≠ keyAt p 0 ↔ Mention p a := by
  rw [Ne,classified]
  constructor
  · intro h
    exact Classical.byContradiction fun z => h (funext fun r => propext
      ⟨fun y => (z ⟨r,y⟩).elim,fun f => (empty p r f).elim⟩)
  rintro ⟨r,y⟩ e
  exact empty p r (congrFun e r ▸ y)

#print axioms classified
#print axioms difference
end JointCost
end Envelope
