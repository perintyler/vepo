import CoverLaw
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

variable {on : Bool}

def gate (w : Word) (a : Nat) (on : Bool) : Row := fun x c n =>
  menu w true x c n ∧ (on=true ∨ x≠a ∨ c≠center w)

def cap (w : Word) := center w+2*w.sum+3
def levels (w : Word) := 2*w.length+1

theorem bound (w : Word) (a : Nat) (on : Bool) :
    Bound (members w) (gate w a on) (cap w) :=
  ⟨(bounds w true).visible,fun _ _ _ t => (bounds w true).row _ _ _ t.1⟩

theorem unitGate (w : Word) (a : Nat) (on : Bool) :
    UnitRows (members w) (gate w a on) :=
  ⟨fun x t => ⟨(unit w true).refl x t,.inr (.inr (Nat.ne_of_lt (middle t)))⟩,
    fun _ _ h => (unit w true).zero _ _ h.1⟩

theorem lengthBound (r : gate w a on x c n) : n≤levels w := by
  unfold levels
  rcases r.1.2 with ⟨_,e⟩|⟨_,_,e⟩|⟨i,_,b,_,rfl⟩
  · omega
  · unfold base at e;omega
  have := List.count_le_length (l:=w) (a:=i)
  unfold fee base
  dsimp only
  split <;> split <;> omega

theorem functional (q : gate w a on x c m) (r : gate w a on x c n) : m=n := by
  have p := q.1.1
  rcases q.1.2 with ⟨rfl,rfl⟩|⟨_,rfl,rfl⟩|⟨i,t,b,rfl,rfl⟩
  · rcases r.1.2 with u|u|⟨i,_,b,e,_⟩
    · exact u.2.symm
    · exact ((Nat.ne_of_lt (middle p)) u.2.1).elim
    exact ((Nat.ne_of_lt (Nat.lt_trans (middle p) (later w i b))) e).elim
  · exact ((centerRow p).mp r.1).2.symm
  exact ((rivalRow p t).mp r.1).symm

#print axioms bound
#print axioms unitGate
#print axioms lengthBound
#print axioms functional
end CoverDAG
end Envelope
