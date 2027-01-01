import FaultGaps
namespace Envelope
namespace HistoryFault
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {f e : Nat} {r : X → Bool} {alt : Word → X → Bool} {A : ReplyCost.Tree X} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryBasis ReplyCost

theorem allBits (b : Basis P S) :
    S.all (bit checkPair Q)=true ↔ Implies Q P := by
  have t : Implies Q (listed S) ↔ ∀ w∈S, Implies Q (HistoryAtom.One w) := HistoryAtom.localLaw
  have u : ∀ w∈S, bit checkPair Q w=true ↔ Implies Q (HistoryAtom.One w) := by
    intro w p
    rw [bit,Bool.not_eq_true']
    exact query (necessary b w p).1
  rw [List.all_eq_true]
  exact ⟨fun h => compose (t.mpr fun w p => (u w p).mp (h w p)) b.same.1,
    fun h w p => (u w p).mpr (t.mp (compose h b.same.2) w p)⟩

def strategy (S : List Word) (f e : Nat) : Tree Word :=
  if S=[] then .stop true else adaptive S f e

theorem fast (S : List Word) (r : Word → Bool) :
    safe r (S.all r) (strategy S f e) f e (adaptivePrice S.length f e) := by
  cases S with
  | nil => simp [strategy,safe]
  | cons w S => simpa [strategy,adaptivePrice] using
      (adaptiveLaw (qs:=w::S) (f:=f) (e:=e) (r:=r))

theorem value (b : Basis P S) {x : Bool} (p : x=true ↔ Implies Q P) :
    x=S.all (bit checkPair Q) := by
  have := p.trans (allBits b).symm
  exact Bool.eq_iff_iff.mpr this

theorem upper (b : Basis P S) (p : adaptivePrice S.length f e≤n) :
    Robust checkPair P (strategy S f e) f e n := by
  intro Q x t
  rw [value b t]
  exact relax (fast _ _) (Nat.le_refl _) (Nat.le_refl _) p

theorem offline (b : Basis P S) (p : fixedPrice S.length f e≤n) :
    Robust checkPair P (batch f e S true) f e n := by
  intro Q x t
  rw [value b t,← Bool.true_and (S.all _)]
  exact relax fixedLaw (Nat.le_refl _) (Nat.le_refl _) p

#print axioms allBits
#print axioms upper
#print axioms offline
end HistoryFault
end Envelope
