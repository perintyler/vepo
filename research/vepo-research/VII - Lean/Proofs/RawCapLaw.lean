import RawCapGap
namespace Envelope
namespace HistoryRawCap
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

def Universal (k d m : Nat) :=
  ∀ Q P, (∀ w, P w → width w≤d ∧ w.length≤m) →
    (Within k Q P ↔ Checks k Q P)

theorem law (k d m : Nat) :
    Universal k d m ↔ k<2 ∨ d≤k ∨ m≤k+1 := by
  constructor
  · intro h
    by_cases a : k<2
    · exact .inl a
    by_cases b : d≤k
    · exact .inr (.inl b)
    by_cases c : m≤k+1
    · exact .inr (.inr c)
    obtain ⟨t,l⟩ := size (n:=k+1) (by omega)
    have j := sharp (k:=k) (n:=k+1) (by omega) (by omega) t (by omega)
    have q := (h _ (One (twice (k+1))) (by rintro _ rfl;omega)).mpr j.1
    exact (a ((j.2 k).mp q)).elim
  intro e Q P p
  rcases e with a|r
  · exact ⟨required,fun _ => noPair a⟩
  apply HistoryRawCap.sufficient
  intro w t
  obtain ⟨l,b⟩ := p w t
  omega

theorem distinctGap (a : 2≤k) (b : k<n) :
    Checks k (Source k n) (One (List.range (n+1))) ∧
      ¬Within k (Source k n) (One (List.range (n+1))) := by
  have h := sharp (w:=List.range (n+1)) a b (by simp) (by simp [rangeWidth])
  exact ⟨h.1,fun r => Nat.not_lt_of_ge a ((h.2 k).mp r)⟩

#print axioms law
#print axioms distinctGap
end HistoryRawCap
end Envelope
