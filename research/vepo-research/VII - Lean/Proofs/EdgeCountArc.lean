import EdgeCountTable
namespace Envelope
namespace HistoryEdgeCount
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {A : Nat → Nat → Prop} {f g : Reader} {r : Ask}

def blank (_ _ : Nat) := False

def only (i j x y : Nat) := x=i ∧ y=j

theorem emptyGraph (p : ∀ i, I i → i<B) :
    Rewire.Box I blank B ∧ DAG blank ∧ Closed I blank := by
  refine ⟨⟨p,fun _ _ e => False.elim e⟩,?_,fun _ _ _ e => False.elim e⟩
  intro i n t
  cases t with
  | self => rfl
  | step e _ => exact False.elim e

theorem oneGraph (p : ∀ i, I i → i<B) (a : I i) (b : I j) (z : i≠j) :
    Rewire.Box I (only i j) B ∧ DAG (only i j) ∧ Closed I (only i j) := by
  refine ⟨⟨p,?_⟩,?_,?_⟩
  · rintro _ _ ⟨rfl,rfl⟩;exact ⟨p _ a,p _ b⟩
  · intro x n t
    cases t with
    | self => rfl
    | step e u =>
      cases u with
      | self => unfold only at e;omega
      | step t _ => unfold only at e t;omega
  rintro _ _ _ ⟨_,rfl⟩;exact b

theorem patternArc (h : Rewire.Box I A B) (t : HistoryEdgeCount.Has I B (row I A) f)
    (l : Allowed I r) (e : f r≠r.1.1) (p : ∀ x y, A x y → x=i ∧ y=j) (z : i≠j) :
    r.1=(i,j) := by
  obtain ⟨⟨x,y⟩,k⟩ := r
  have u := Rewire.units I A
  obtain ⟨n,b⟩ := HistoryUnknown.extract (Rewire.cut h) u l.1 l.2.1 e l.2.2 (t _ l)
  have xy : x≠y := by
    intro v
    have s : Best (row I A) [x,y] x 0 := by rw [← v];exact HistoryPairProbe.self u l.1
    exact e (unique b s).1
  change Best (row I A) [x,y] (f ((x,y),k)) n at b
  change f ((x,y),k)≠x at e
  generalize m : f ((x,y),k)=c at *
  obtain ⟨_,_,a,d,_⟩ := HistoryPairCost.split b.1
  have first : x=i ∧ c=j := by
    cases a.2 with
    | self => exact False.elim (e rfl)
    | step v w =>
      cases w with
      | self => exact p _ _ v
      | step v' _ => have := p _ _ v;have := p _ _ v';omega
  cases d.2 with
  | self => exact Prod.ext first.1 first.2
  | step a _ => have := p _ _ a;omega

#print axioms emptyGraph
#print axioms oneGraph
#print axioms patternArc
end HistoryEdgeCount
end Envelope
