import LinkLaw
import GatePrint
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

def table (w : Word) (a b : Nat) (on : Bool) : Row := fun x c n =>
  link w a b true x c n ∧ (on=true ∨ x≠b ∨ c≠center w)

theorem bound (p : Mark w a b) (on : Bool) :
    Bound (members w) (table w a b on) (CoverDAG.cap w) :=
  ⟨(HistoryDirect.bound p true).visible,fun _ _ _ t => (HistoryDirect.bound p true).row _ _ _ t.1⟩

theorem units (w : Word) (a b : Nat) (on : Bool) : UnitRows (members w) (table w a b on) :=
  ⟨fun x t => ⟨(HistoryDirect.unit w a b true).refl x t,.inr (.inr (Nat.ne_of_lt (middle t)))⟩,
    fun _ _ h => (HistoryDirect.unit w a b true).zero _ _ h.1⟩

theorem fork (p : Mark w a b) :
    table w a b on x c n ↔ CoverDAG.gate w b on x c n ∨ (x=a ∧ c=b ∧ n=toll w) := by
  constructor
  · rintro ⟨r|r,t⟩
    · exact .inl ⟨r,t⟩
    exact .inr r
  rintro (⟨r,t⟩|⟨rfl,rfl,rfl⟩)
  · exact ⟨.inl r,t⟩
  exact ⟨.inr ⟨rfl,rfl,rfl⟩,.inr (.inl p.2.2)⟩

theorem high (p : Mark w a b) : CoverDAG.levels w≤toll w := by
  have l := HistoryShape.two (w:=w) ⟨a,p.1,b,p.2.1,p.2.2⟩
  have := Nat.mul_le_mul_left w.length (show 2≤base w by unfold base;omega)
  unfold CoverDAG.levels toll
  omega

theorem functional (p : Mark w a b) (q : table w a b on x c m) (r : table w a b on x c n) :
    m=n := by
  rcases (fork p).mp q with h|⟨rfl,rfl,rfl⟩
  · rcases (fork p).mp r with g|⟨rfl,rfl,rfl⟩
    · exact CoverDAG.functional h g
    exact (p.2.2 (selfOnly p.2.1 h.1).symm).elim
  rcases (fork p).mp r with r|r
  · exact (p.2.2 (selfOnly p.2.1 r.1).symm).elim
  exact r.2.2.symm

#print axioms bound
#print axioms units
#print axioms fork
#print axioms high
#print axioms functional
end HistoryBridge
end Envelope
