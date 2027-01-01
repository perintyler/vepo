import UnknownOne
namespace Envelope
namespace HistoryUnknown
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {f g : Nat → Nat}

def infer (C x y : Nat) (f g : Nat → Nat) :=
  match HistoryUnknown.one C x y f with
  | some v => some v
  | none => HistoryUnknown.one C y x g

theorem inferLaw (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y) (a : x≠y)
    (l : Ceiling C I H) (t : Table C B H x y f) (r : Table C B H y x g) :
    HistoryUnknown.infer C x y f g=some (n,c) ↔ Best H [x,y] c n := by
  unfold HistoryUnknown.infer
  cases e : HistoryUnknown.one C x y f with
  | none =>
    change HistoryUnknown.one C y x g=some (n,c) ↔ _
    rw [oneLaw h u q p l r]
    refine ⟨fun v => HistoryPairProbe.reverse v.2,fun b => ⟨?_,HistoryPairProbe.reverse b⟩⟩
    intro z
    have x' : c≠x := by omega
    have w := (oneLaw h u p q l t).mpr ⟨x',b⟩
    rw [e] at w
    cases w
  | some w =>
    obtain ⟨i,j⟩ := w
    have b := ((oneLaw h u p q l t).mp e).2
    change some (i,j)=some (n,c) ↔ _
    rw [Option.some.injEq,Prod.mk.injEq]
    exact ⟨by rintro ⟨rfl,rfl⟩;exact b,fun a => ⟨(unique b a).2,(unique b a).1⟩⟩

theorem noneLaw (h : Bound I H B) (u : UnitRows I H) (p : I x) (q : I y) (a : x≠y)
    (l : Ceiling C I H) (t : Table C B H x y f) (r : Table C B H y x g) :
    HistoryUnknown.infer C x y f g=none ↔ ∀ c, ¬ Picks H [x,y] c := by
  constructor
  · rintro e c ⟨_,n,b⟩
    have := (inferLaw h u p q a l t r).mpr b
    rw [e] at this
    cases this
  intro v
  cases e : HistoryUnknown.infer C x y f g with
  | none => rfl
  | some w =>
    obtain ⟨n,c⟩ := w
    exact False.elim (v c ⟨by simp,n,(inferLaw h u p q a l t r).mp e⟩)

#print axioms inferLaw
#print axioms noneLaw
end HistoryUnknown
end Envelope
