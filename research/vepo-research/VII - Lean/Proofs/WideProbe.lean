import WideCount
namespace Envelope
namespace HistoryWidth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite

theorem own (p : 0<w.length) (l : w.length≤d) : Small d w :=
  ⟨w,p,l,fun _ => rfl⟩

theorem raw (d : Nat) : Short (Words d) d := fun _ p m => own (positive m) p

theorem single (d : Nat) : Short (One (List.range d)) d := by
  intro w h m
  obtain rfl : w=List.range d := h
  exact own (positive m) (by simp)

theorem only : Implies Q (One (List.range d)) ↔ (2≤d → Wide Q d) :=
  tight (single d) rfl

theorem allWords : Implies Q (Words d) ↔ (2≤d → Wide Q d) :=
  tight (raw d) (by simp [Words])

theorem allSmall : Implies Q (Small d) ↔ (2≤d → Wide Q d) := by
  by_cases h : 2≤d
  · exact tight (fun _ p _ => p) (own (by simp;omega) (by simp))
  exact ⟨fun _ t => (h t).elim,fun _ => low (fun _ p _ => p) (by omega)⟩

theorem oneProbe (t : 2≤d) :
    reply checkPair Q (List.range d)=false ↔ Wide Q d := by
  rw [query (byRange t),only]
  exact ⟨fun f => f t,fun p _ => p⟩

theorem singleTest (t : 2≤d) :
    (Implies Q (Words d) ↔ reply checkPair Q (List.range d)=false) ∧
    (Implies Q (Small d) ↔ reply checkPair Q (List.range d)=false) := by
  rw [allWords,allSmall,query (byRange t),only]
  exact ⟨Iff.rfl,Iff.rfl⟩

#print axioms only
#print axioms allWords
#print axioms allSmall
#print axioms oneProbe
#print axioms singleTest
end HistoryWidth
end Envelope
