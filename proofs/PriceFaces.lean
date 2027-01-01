import PriceSandwich
namespace Envelope
namespace Prices
open Copies MaxKey Residual
variable {I : Nat → Prop} {H G : Row} {u v w r t : Word} {i j d n : Nat}

def Low (I : Nat → Prop) (H : Row) (u r : Word) (i n : Nat) :=
  Live H I (u++r) i ∧ cost H u i = n ∧ ∀ j, Live H I (u++r) j → n ≤ cost H u j

def High (I : Nat → Prop) (H : Row) (u r : Word) (i n : Nat) :=
  Live H I (u++r) i ∧ cost H u i = n ∧ ∀ j, Live H I (u++r) j → cost H u j ≤ n

theorem low (a : Pure I H G) (o : Over I (u++r)) (h : Low I H u r i n) :
    Low I G u r i n := by
  obtain ⟨f,e,b⟩ := h
  have l : ∀ j, Live G I (u++r) j → n ≤ cost G u j := by
    intro j p
    obtain ⟨d,_,z,_,x,_⟩ := sandwich a o p
    have := b d z
    omega
  obtain ⟨d,_,z,_,x,_⟩ := sandwich (symmetric a) o f
  have := l d z
  exact ⟨(live a o).mp f,by rcases x with m|⟨rfl,_⟩ <;> omega,l⟩

theorem high (a : Pure I H G) (o : Over I (u++r)) (h : High I H u r i n) :
    High I G u r i n := by
  obtain ⟨f,e,b⟩ := h
  have l : ∀ j, Live G I (u++r) j → cost G u j ≤ n := by
    intro j p
    obtain ⟨_,d,_,z,_,x⟩ := sandwich a o p
    have := b d z
    omega
  obtain ⟨_,d,_,z,_,x⟩ := sandwich (symmetric a) o f
  have := l d z
  exact ⟨(live a o).mp f,by rcases x with m|⟨rfl,_⟩ <;> omega,l⟩

theorem extremes (a : Pure I H G) (o : Over I (u++r)) :
    (Low I H u r i n ↔ Low I G u r i n) ∧ (High I H u r i n ↔ High I G u r i n) :=
  ⟨⟨low a o,low (symmetric a) o⟩,⟨high a o,high (symmetric a) o⟩⟩

theorem bounded (a : Pure I H G) (o : Over I (u++r)) :
    (∀ i, Live H I (u++r) i → cost H u i ≤ n) ↔
    (∀ i, Live G I (u++r) i → cost G u i ≤ n) := by
  constructor
  · intro h i p
    obtain ⟨_,d,_,z,_,x⟩ := sandwich a o p
    have := h d z
    omega
  intro h i p
  obtain ⟨_,d,_,z,_,x⟩ := sandwich (symmetric a) o p
  have := h d z
  omega

#print axioms extremes
#print axioms bounded
end Prices
end Envelope
