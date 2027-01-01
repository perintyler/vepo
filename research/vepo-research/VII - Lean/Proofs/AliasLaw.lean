import AliasReach
namespace Envelope
namespace HistoryAliases
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual
variable {F f : Nat → Nat}

def Filtered (d : Nat) :=
  ∀ (I : Nat → Prop) H G B u w, Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G → Over I w → Mixed w →
    Limited d 1 I H G u → width u≤d+width w →
    HistoryWidth.Small (min d (width u)) w → EqualPicks H G w

theorem sufficient (t : Condition d k Q P) (y : Filtered d) : Transfer d k 1 1 Q P := by
  intro I H G B a h g r s q w p
  by_cases j : k<2
  · exact trivialCap (m:=0) (Q:=fun _ => False) (P:=P) j _ _ _ _ a h g r s
      (fun _ t => t.elim) _ p
  by_cases z : Mixed w
  · obtain ⟨v,b,c,l⟩ := HistoryAliases.trigger t (by omega) ⟨w,p,z⟩
    have e := HistoryHorizon.detect h g c l (q _ b)
    apply HistoryBoth.sound z
    constructor
    · intro i j x y
      by_cases b : i=j
      · subst j
        exact iff_of_true ⟨0,r.refl _ x⟩ ⟨0,s.refl _ x⟩
      exact e i j x y b
    intro v b m f o
    by_cases u : Mixed (v.map f)
    · obtain ⟨v',p',l',q'|q'⟩ := t _ ⟨u,overCap a o,v,⟨m,w,p,b⟩,f,rfl⟩
      · exact raw h g o u (q _ p') l' q'
      exact y I H G B v' _ h g r s o u (q _ p') l' q'
    exact HistoryAcyclic.unweighted r s o (by simpa using HistoryShape.two m) u
  exact (HistoryBoth.alone h g z).mpr (units r s)

theorem one (l : d≤1) : Transfer d k 1 1 Q P ↔ Condition d k Q P := by
  refine ⟨HistoryMutual.necessary,fun t => HistoryAliases.sufficient t ?_⟩
  rintro I H G B u w _ _ _ _ _ m _ _ ⟨v,a,b,r⟩
  have := HistoryShape.two (mixedRatio m r a)
  omega

#print axioms sufficient
#print axioms one
end HistoryAliases
end Envelope
