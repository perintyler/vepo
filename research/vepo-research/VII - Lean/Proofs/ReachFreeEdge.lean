import ReachFreeCore
namespace Envelope
namespace HistoryReachFree
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {A : Nat → Nat → Prop}

theorem direct (u : UnitRows I H) (q : I y) (z : x≠y) (p : H x y 1)
    (r : ¬H y x 1) : Best H [x,y] y 1 := by
  refine ⟨pairSum (i:=1) (j:=0) p (u.refl _ q),?_⟩
  intro c n v
  obtain ⟨i,j,b,t,rfl⟩ := HistoryPairCost.split v
  have f : i=0 → x=c := fun e => u.zero _ _ (e ▸ b)
  have g : j=0 → y=c := fun e => u.zero _ _ (e ▸ t)
  have h : j=1 → x≠c := by rintro rfl rfl;exact r t
  unfold Before
  omega

theorem unitEdge (p : I x) (q : I y) (s : DAG A) (w : row I A x y 1) :
    Link I (row I A) x y := by
  have z : x≠y := by rintro rfl;have := s _ _ w.2;omega
  have no : ¬row I A y x 1 := by
    intro h
    have := s _ _ (Rewire.append w.2 h.2)
    omega
  exact ⟨p,q,by simp,1,direct (Rewire.units ..) q z w no⟩

theorem sound (p : I x) (t : Route (Link I (row I A)) x y n) :
    Reach (row I A) x y := by
  induction t with
  | self i => exact ⟨0,p,.self _⟩
  | step a _ ih =>
    obtain ⟨_,q,_,_,b⟩ := a
    obtain ⟨_,_,h,_,_⟩ := HistoryPairCost.split b.1
    obtain ⟨_,_,r⟩ := ih q
    exact ⟨_,p,Rewire.append h.2 r⟩

theorem short (s : DAG A) (l : Ceiling C I (row I A)) (a : C≤1) :
    Generated I (row I A) := by
  intro x y p q
  refine ⟨?_,fun ⟨_,t⟩ => HistoryReachFree.sound p t⟩
  intro r
  have b := l _ _ p r
  have w := (Copies.shortest r).1
  rcases (show Copies.dist (row I A) x y=0 ∨ Copies.dist (row I A) x y=1 by omega) with e|e
  · have := (Rewire.units I A).zero _ _ (e ▸ w)
    subst y
    exact ⟨0,.self _⟩
  exact ⟨1,.step (unitEdge p q s (e ▸ w)) (.self _)⟩

#print axioms direct
#print axioms unitEdge
#print axioms sound
#print axioms short
end HistoryReachFree
end Envelope
