import PairDisjoint
namespace Envelope
namespace HistoryPairCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryDeep
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem oldIndex (s : Separate I H E) (r : UnitRows I H)
    (p : Entry I E x a 0) (b : Path E H x c n) (l : ∀ i m, H i c m → m=0) :
    a=c := by
  cases p with
  | stop i =>
    have q := (fromOld s i).mp b
    exact r.zero _ _ (l _ _ q ▸ q)

theorem sink (v : Visible a) (h : fork i j a 2 k) : k=if a=0 then i else j := by
  rcases h.2 with ⟨e,_⟩|⟨_,e⟩
  · unfold Visible at v;omega
  exact e

theorem expensive (s : Separate Visible H E) (r : UnitRows Visible H)
    (g : Separate Visible (fork i C) E) (a : 0<i) (l : i+1≥C) (p : 0<C)
    (h : Best (Path E (fork i C)) [x,y] 2 t)
    (b : Sum (Path E H) [x,y] c n) (z : ∀ i m, H i c m → m=0) :
    2*C<t ∨ (2*C≤t ∧ c<2) := by
  have f := (g.2 0 2 i ⟨by simp [Visible],.inr ⟨rfl,rfl⟩⟩).2
  obtain ⟨u,v,h₁,h₂,rfl⟩ := HistoryPairCost.split h.1
  obtain ⟨a₁,d₁,k₁,x₁,e₁,r₁,rfl⟩ := splitPath g f h₁
  obtain ⟨a₂,d₂,k₂,x₂,e₂,r₂,rfl⟩ := splitPath g f h₂
  have y₁ := sink x₁ r₁
  have y₂ := sink x₂ r₂
  have ne : a₁≠a₂ := by
    rintro rfl
    have b := (HistoryDeep.unit a p).refl _ x₁
    have q := h.2 _ _ (pairSum (glue e₁ b) (glue e₂ b))
    unfold Before at q
    split at y₁ <;> split at y₂ <;> omega
  obtain ⟨_,_,b₁,b₂,_⟩ := HistoryPairCost.split b
  have j₁ : d₁=0 → a₁=c := fun e => oldIndex s r (e ▸ e₁) b₁ z
  have j₂ : d₂=0 → a₂=c := fun e => oldIndex s r (e ▸ e₂) b₂ z
  unfold Visible at x₁ x₂
  split at y₁ <;> split at y₂ <;> omega

#print axioms oldIndex
#print axioms sink
#print axioms expensive
end HistoryPairCost
end Envelope
