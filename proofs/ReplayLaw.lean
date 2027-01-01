import ReplayPrint
namespace Envelope
namespace HistoryReplay
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps

variable {o : Origin}

structure Certificate (k : Nat) (T S : List Word) (v : Word) (o : Origin) : Prop where
  valid : Valid S v o
  fit : Fits k (members v)
  graphs : Example (listed T) (listed S) v
  agree : Agree (listed T) (members v) (old v true) (old v false)
  legal : Legal (members v) (future o v)
  disjoint : ∀ on, Separate (members v) (old v on) (future o v)
  named : Named o.original (name o v)
  visible : Over (fun i => members v i ∨ (future o v).fresh i) (o.original.map (name o v))
  table : ∀ i w, (i,w)∈appends o v ↔ (future o v).fresh i ∧ (future o v).parents i=w
  selected : ∀ on, chosen o v on=o.selected.map (name o v)
  winner : ∀ on, Picks (Path (future o v) (old v on)) (chosen o v on) (center v) ↔ on=true
  differs : ¬Same (Path (future o v) (old v true)) (Path (future o v) (old v false))
      (o.original.map (name o v))

theorem cert (h : Valid S v o) (m : Mixed v) (l : width v≤k)
    (e : Example (listed T) (listed S) v) : Certificate k T S v o := by
  obtain ⟨a,b,c,d⟩ := lawful h
  exact ⟨h,HistoryInterface.capLaw.mpr l,e,e.2.2.2.2.2.2.1,a,b,c,d,
    fun _ _ => printLaw h,arm h m,changes h m,separates h m⟩

theorem selectedMiss (p : miss k T S=some v) :
    ∃ o, run k T S=some (record o v) ∧ Certificate k T S v o := by
  have t := (listLaw k S).1 _ (List.mem_of_find?_eq_some p)
  obtain ⟨o,h⟩ := complete t
  exact ⟨o,by simp [run,p,h],cert (sound h) t.1 t.2.1 (reject p).2⟩

theorem law (k : Nat) (T S : List Word) :
    (run k T S=none ↔ Within k (listed T) (listed S)) ∧
    (¬Within k (listed T) (listed S) →
      ∃ v o, run k T S=some (record o v) ∧ Certificate k T S v o) := by
  rw [← noneLaw]
  cases h : miss k T S with
  | none => simp [run,h]
  | some v =>
    obtain ⟨o,e,c⟩ := selectedMiss h
    exact ⟨by simp [e],fun _ => ⟨_,_,e,c⟩⟩

#print axioms cert
#print axioms selectedMiss
#print axioms law
end HistoryReplay
end Envelope
