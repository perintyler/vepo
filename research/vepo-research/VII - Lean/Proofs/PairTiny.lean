import PairBasic
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem tinyCost (u : UnitRows I H) (r : Ceiling C I H) (l : C≤1)
    (p : I x) (q : I y) (b : Best H [x,y] c n) :
    n=(if x=c then 0 else 1)+(if y=c then 0 else 1) := by
  have bound : ∀ i, I i → ∀ j, H i c j →
      H i c (if i=c then 0 else 1) ∧ (if i=c then 0 else 1)≤j := by
    intro i e j t
    split
    · next z => subst i;exact ⟨u.refl _ e,Nat.zero_le _⟩
    next z =>
      have s := Copies.shortest ⟨_,t⟩
      have g := r _ _ e ⟨_,t⟩
      have y : Copies.dist H i c≠0 := fun a => z (u.zero _ _ (a ▸ s.1))
      have f := s.2 _ t
      exact ⟨(show Copies.dist H i c=1 by omega) ▸ s.1,by omega⟩
  obtain ⟨i,j,a,f,rfl⟩ := HistoryPairCost.split b.1
  obtain ⟨x',l₁⟩ := bound _ p _ a
  obtain ⟨y',l₂⟩ := bound _ q _ f
  have y := b.2 _ _ (pairSum x' y')
  unfold Before at y
  omega

theorem tiny (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (a : Limited d m I H G [0,1]) (r : Ceiling C I H) (s : Ceiling C I G) (l : C≤1) :
    Seen I H G [0,1] := by
  have y := HistoryPairProbe.unary h g u v a
  have b : Mixed [0,1] := mixedLaw.mp (by decide)
  apply HistoryShape.sound b
  refine ⟨HistoryBoth.reach h g b y,?_⟩
  intro w j t F o c n
  rw [HistoryPairProbe.face j t] at o ⊢
  have z := HistoryBoth.extract h g y (.inl rfl) b F o c
  have p : I (F 0) := o _ (List.mem_map_of_mem (by simp))
  have q : I (F 1) := o _ (List.mem_map_of_mem (by simp))
  constructor
  · intro b
    obtain ⟨_,_,f⟩ := z.mp ⟨by simp,n,b⟩
    exact ((tinyCost v s l p q f).trans (tinyCost u r l p q b).symm) ▸ f
  intro b
  obtain ⟨_,_,f⟩ := z.mpr ⟨by simp,n,b⟩
  exact ((tinyCost u r l p q f).trans (tinyCost v s l p q b).symm) ▸ f

#print axioms tinyCost
#print axioms tiny
end HistoryPairProbe
end Envelope
