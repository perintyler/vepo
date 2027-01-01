import WideProbe
namespace Envelope
namespace HistoryWidth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite

theorem rangeBound : Implies (One (List.range d)) P ↔ Short P d := by
  constructor
  · intro h w p m
    obtain ⟨v,t,u,b,r,f,e⟩ := rawLaw.mp (unitLaw.mp h) w p m
    obtain rfl : v=List.range d := t
    refine ⟨u.map f,by simpa using positive r,?_,e⟩
    simpa using faceLe b
  exact fun s => HistoryWidth.sufficient
    (d:=d) ⟨_,rfl,Nat.le_of_eq (rangeWidth _).symm⟩ s

theorem cap : Implies (Words d) P ↔ Short P d := by
  constructor
  · exact fun h => rangeBound.mp (compose (rangeBound.mpr (raw d)) h)
  exact fun s => compose (includeAll (by simp [HistoryAtom.One,Words])) (rangeBound.mpr s)

theorem uniform : (∀ Q, Wide Q d → Implies Q P) ↔ Short P d := by
  constructor
  · exact fun h => rangeBound.mp (h _ ⟨_,rfl,Nat.le_of_eq (rangeWidth _).symm⟩)
  exact fun s _ h => HistoryWidth.sufficient h s

theorem cutoff : Testable P ↔ ∃ d, Implies (One (List.range d)) P := by
  simp only [rangeBound,byAnyTree,Bounded]

theorem ordered (h : 2≤k) :
    Implies (One (List.range d)) (One (List.range k)) ↔ k≤d := by
  rw [only]
  simp [h,Wide,HistoryAtom.One,rangeWidth]

#print axioms rangeBound
#print axioms cap
#print axioms uniform
#print axioms cutoff
#print axioms ordered
end HistoryWidth
end Envelope
