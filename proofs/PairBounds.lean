import PairProbeSolve
import SearchTree
namespace Envelope
namespace HistoryPairRead
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript
variable {F f D : Nat → Nat} {C lo hi fuel : Nat} {reply : Nat → Bool} {U : Extension}

def bottom (y c : Nat) := if c=y then 1 else 2

def top (C y c : Nat) := if c=y then C else 2*C

theorem range (u : UnitRows I H) (p : I x) (q : I y) (z : c≠x)
    (h : Best H [x,y] c n) (l : Ceiling C I H) :
    bottom y c≤n ∧ n≤top C y c := by
  obtain ⟨i,j,t,r,rfl⟩ := HistoryPairCost.split h.1
  have i' : i≠0 := fun e => z (u.zero _ _ (e ▸ t)).symm
  by_cases e : c=y
  · subst y
    have f := h.2 _ _ (pairSum (Copies.shortest ⟨_,t⟩).1 (u.refl _ q))
    have := l _ _ p ⟨_,t⟩
    unfold Before at f
    simp [bottom,top]
    omega
  have j' : j≠0 := fun a => e (u.zero _ _ (a ▸ r)).symm
  have := HistoryPairProbe.cap l p q h
  simp [bottom,top,e]
  omega

def offset (x c : Nat) := if c<x then 0 else 1

def length (x c j : Nat) := j+offset x c+1

theorem cut (z : c≠x) :
    Before n c (j+offset x c) x ↔ n≤j := by
  unfold Before offset
  split <;> omega

#print axioms range
#print axioms cut
end HistoryPairRead
end Envelope
