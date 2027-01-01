import IfaceDAG
namespace Envelope
namespace HistoryInterface
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

def Limited (d : Nat) (w : Word) := width w≤d

theorem noPair (l : k<2) : Within k Q P := by
  apply lift
  intro w t
  have a : 2≤width w := mixedLaw.mpr t.1
  have := t.2.1
  omega

theorem self (p : P w) (m : Mixed w) (l : width w≤k) : Targets k P w :=
  ⟨m,l,w,⟨m,w,p,.inl rfl⟩,id,List.map_id _⟩

theorem fullTest : Within k Q Full ↔ Implies Q (Limited k) := by
  rw [exactLaw,Implies,unitLaw,rawLaw]
  exact ⟨fun c w l m => c w (self trivial m l),fun c w t => c w t.2.1 t.1⟩

theorem limited (e : k≤d) : Within k (Limited d) Full := by
  apply fullTest.mpr
  exact includeAll fun _ t => Nat.le_trans t e

theorem threshold : Within k (Limited d) Full ↔ (2≤k → k≤d) := by
  constructor
  · intro c t
    obtain ⟨w,p,s⟩ := HistoryWidth.witness (fullTest.mp c) (w:=List.range k)
      (show width (List.range k)≤k by simp [rangeWidth]) (byRange t)
    rw [rangeWidth] at s
    exact Nat.le_trans s p
  intro a
  by_cases h : 2≤k
  · exact limited (a h)
  exact noPair (by omega)

theorem classification (p : ∀ w, P w → width w≤k) :
    Within k Q P ↔ Implies Q P := by
  constructor
  · intro c
    apply unitLaw.mpr
    apply rawLaw.mpr
    exact fun w t m => exactLaw.mp c w (self t m (p w t))
  exact fun c I H G B _ => c I H G B

#print axioms noPair
#print axioms fullTest
#print axioms threshold
#print axioms classification
end HistoryInterface
end Envelope
