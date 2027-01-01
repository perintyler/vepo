import FreshLaw
namespace Envelope
namespace HistorySpan
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

def Shallow (k : Nat) (I : Nat → Prop) (H : Row) (w : Word) :=
  ∀ v, Face w v → Mixed v → ∀ F, Over I (v.map F) →
    ∀ c n, Best H (v.map F) c n → ∀ x∈v, Copies.dist H (F x) c ≤ k

def Gap (k : Nat) (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ v, Face w v → Mixed v → ∀ F, Over I (v.map F) →
    ∀ c n t, Best H (v.map F) c n → Best G (v.map F) c t → n<t →
      ∃ D, n≤HistoryCaps.total k D v ∧ HistoryCaps.total k D v<t

theorem shallow (l : ∀ x c, I x → Reach H x c → Copies.dist H x c≤k) :
    Shallow k I H w := by
  intro v _ _ F o c n b x p
  have e := List.mem_map_of_mem (f:=F) p
  exact l _ _ (o _ e) (Copies.common b.1 _ e)

theorem gap (l : Shallow k I H w) : Gap k I H G w := by
  intro v j m F o c n t h _ r
  let D := fun x => min n (Copies.dist H (F x) c)
  have a : HistoryCaps.total k D v=n := by
    have f := matchTotal h
    simp only [HistoryCaps.total,List.map_map] at f ⊢
    refine Eq.trans (congrArg List.sum (List.map_congr_left ?_)) f
    intro x p
    have s := l v j m F o c n h x p
    exact Nat.min_eq_right (Nat.le_trans (Nat.min_le_right ..) s)
  exact ⟨D,by omega,by omega⟩

#print axioms shallow
#print axioms gap
end HistorySpan
end Envelope
