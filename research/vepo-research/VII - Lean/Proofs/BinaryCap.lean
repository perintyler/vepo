import BinaryCommon
namespace Envelope
namespace HistoryBinary
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

theorem shrink (s : Short P B) : Short (Targets k P) B :=
  rangeBound.mp (compose (rangeBound.mpr s) (capTarget.mpr (forward _ _)))

theorem observe (a : 2≤k) (s : Short (Targets k P) B) : Short (Splits P) B :=
  fun w p m => s w (flags a p) m

theorem recover (s : Short (Splits P) B) : Short P (common B) :=
  uniformShort (pos _) (combine s)

theorem uniformLaw : Bounded P ↔ ∃ d, 0<d ∧ Uniform P d := by
  constructor
  · rintro ⟨B,s⟩
    exact ⟨_,pos _,combine (observe (k:=2) (by decide) (shrink s))⟩
  rintro ⟨_,p,t⟩
  exact ⟨_,uniformShort p t⟩

theorem splitsLaw : Bounded (Splits P) ↔ Bounded P :=
  ⟨fun ⟨_,s⟩ => ⟨_,recover s⟩,fun ⟨_,s⟩ => ⟨_,observe (k:=2) (by decide) (shrink s)⟩⟩

theorem capLaw (a : 2≤k) : Bounded (Targets k P) ↔ Bounded P :=
  ⟨fun ⟨_,s⟩ => splitsLaw.mp ⟨_,observe a s⟩,fun ⟨_,s⟩ => ⟨_,shrink s⟩⟩

#print axioms shrink
#print axioms observe
#print axioms recover
#print axioms uniformLaw
#print axioms splitsLaw
#print axioms capLaw
end HistoryBinary
end Envelope
