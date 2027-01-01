import LineRows
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open CoverDAG
variable {o : Origin}

structure Output (k : Nat) (T S : List Word) (v : Word) (o : Origin) : Prop where
  valid : Valid S v o
  fit : Fits k (members v)
  graphs : Example (listed T) (listed S) v
  legal : Legal (members v) (next o v)
  separate : ∀ on, Separate (members v) (old v on) (next o v)
  named : Named o.original (tip (ceiling v) 0)
  visible : Over (next o v).fresh (query o v)
  ordered : Ready v.eraseDups (schedule o v)
  size : (schedule o v).length=width o.original
  table : ∀ i w, (i,w)∈schedule o v ↔ (next o v).fresh i ∧ (next o v).parents i=w
  unary : ∀ i, (next o v).fresh i → ((next o v).parents i).length=1
  selected : ∀ on, observed o v on=active o v
  result : ∀ on, Picks (Path (next o v) (old v on)) (observed o v on) (center v) ↔ on=true
  differs : ¬Same (Path (next o v) (old v true)) (Path (next o v) (old v false)) (query o v)

theorem output (p : shortest k T S=some v) :
    ∃ o, single k T S=some (packet o v) ∧ Output k T S v o := by
  have b := (leastLength p).1.1
  obtain ⟨o,r⟩ := complete b
  have h := HistoryReplay.sound r
  have m := b.1
  have g : Legal (members v) (next o v) := by
    apply legal (subset h.2.1) (u:=v) (oldBound v true).visible
    · rw [h.2.2]
      exact List.Subset.refl _
    · exact fun _ t => t
    exact picked (mixedFace h m)
  refine ⟨o,by simp [single,p,r],h,(atLength p).1,(atLength p).2,g,
    fun on => sep (oldBound v on),HistoryShape.distinct _ _ _,?_,ready h m,count h,
    fun _ _ => table h,fun i _ => unary i,
    arm h m,picks h m,change h m⟩
  intro x t
  obtain ⟨i,a,rfl⟩ := List.mem_map.mp t
  exact ⟨i,a,rfl⟩

theorem law (k : Nat) (T S : List Word) :
    (single k T S=none ↔ Within k (listed T) (listed S)) ∧
    (¬Within k (listed T) (listed S) →
      ∃ v o, single k T S=some (packet o v) ∧ Output k T S v o ∧
        ∀ n, Attains (listed T) (listed S) k n ↔ v.length≤n) := by
  rw [← withinLaw]
  cases p : shortest k T S with
  | none => simp [single,p]
  | some v =>
    obtain ⟨o,e,c⟩ := output p
    exact ⟨by simp [e],fun _ => ⟨_,_,e,c,(leastLength p).2.2⟩⟩

#print axioms output
#print axioms law
end HistoryLine
end Envelope
