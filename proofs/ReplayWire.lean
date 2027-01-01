import ReplayWinner
namespace Envelope
namespace HistoryReplay
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps

open CoverDAG Rewire
variable {o : Origin}

def startAt (o : Origin) (v : Word) := ceiling v + o.original.sum + 1

def name (o : Origin) (v : Word) := tip (startAt o v) (base v)

def future (o : Origin) (v : Word) :=
  wire o.original o.selected (startAt o v) (base v)
    (owner o.selected) o.rename (fun _ => base v)

theorem bound (o : Origin) (v : Word) (on : Bool) :
    Bound (members v) (old v on) (startAt o v) :=
  raiseBound (oldBound v on) (by unfold startAt;omega)

theorem over (h : Valid S v o) : Over (members v) (o.selected.map o.rename) := by
  rw [h.2.2]
  exact fun _ p => p

theorem mixedFace (h : Valid S v o) (m : Mixed v) : Mixed o.selected :=
  sourceMixed (f:=o.rename) (by rw [h.2.2];exact List.Subset.refl _) m

theorem other (m : Mixed w) : ∃ y∈w, y≠x := by
  obtain ⟨i,a,j,b,n⟩ := m
  by_cases t : i=x
  · exact ⟨j,b,t ▸ Ne.symm n⟩
  exact ⟨i,a,t⟩

theorem lawful (h : Valid S v o) :
    Legal (members v) (future o v) ∧
    (∀ on, Separate (members v) (old v on) (future o v)) ∧
    Named o.original (name o v) ∧
    Over (fun i => members v i ∨ (future o v).fresh i) (o.original.map (name o v)) :=
  ⟨lawfulWire (over h),fun on => wireSep (bound o v on),
    HistoryShape.distinct _ _ _,visibleTip _ _ _⟩

theorem observe (h : Valid S v o) (m : Mixed v) (on : Bool) :
    Picks (Path (future o v) (old v on)) (o.selected.map (name o v)) (center v) ↔
      on=true := by
  have a := picked (mixedFace h m)
  obtain ⟨y,b,c⟩ := other (x:=owner o.selected) (mixedFace h m)
  have l : o.original.sum<startAt o v := by unfold startAt;omega
  have z : center v<startAt o v := by
    have := ((bound o v true).row _ _ _ (Copies.common (before m).1 _ (picked m)).choose_spec).2
    exact this
  rw [future,name,HistoryShape.cost (bound o v on) l (subset h.2.1) (over h) b c a z,
    h.2.2,totalCost]
  cases on with
  | false =>
    exact ⟨fun ⟨_,t,_⟩ => (after m t).elim,by simp⟩
  | true =>
    have e : o.selected.length=v.length := by simpa using congrArg List.length h.2.2
    exact ⟨fun _ => rfl,fun _ => ⟨_,before m,by rw [e];exact Nat.le_refl _⟩⟩

#print axioms lawful
#print axioms observe
end HistoryReplay
end Envelope
