import AddUnion
namespace Envelope
namespace HistoryAdd
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryRefine

theorem appendIndependent (s : Independent S) (t : Independent T)
    (a : Apart (listed S) (listed T)) : Independent (S++T) := by
  intro w p
  rcases List.mem_append.mp p with u|v
  · refine ⟨(s _ u).1,?_⟩
    rw [List.erase_append_left _ u]
    intro x q
    rcases List.mem_append.mp q with b|c
    · exact (s _ u).2 _ b
    exact (a _ u _ c).2
  have e : w∉S := fun h => (a _ h _ v).1 (reflexive (t _ v).1)
  refine ⟨(t _ v).1,?_⟩
  rw [List.erase_append_right _ e]
  intro x q
  rcases List.mem_append.mp q with b|c
  · exact (a _ b _ v).1
  exact (t _ v).2 _ c

theorem appendBasis (s : Basis P S) (t : Basis Q T) :
    Basis (Join P Q) (S++T) ↔ Apart (listed S) (listed T) := by
  constructor
  · intro b u p v q
    have e := (List.nodup_append.mp (HistoryBasis.distinct b)).2.2 u p v q
    have x : u∈S++T := List.mem_append.mpr (.inl p)
    have y : v∈S++T := List.mem_append.mpr (.inr q)
    exact ⟨fun r => e (HistoryIso.apart b x y r),
      fun r => e (HistoryIso.apart b y x r).symm⟩
  intro a
  exact HistoryBasis.sufficient (unionList s.same t.same)
    (appendIndependent (necessary s) (necessary t) a)

theorem sizeIff (s : Basis P S) (t : Basis Q T) {U : List Word}
    (b : Basis (Join P Q) U) :
    U.length=S.length+T.length ↔ Apart (listed S) (listed T) := by
  rw [← appendBasis s t,← List.length_append]
  exact ⟨fun e => equalLength b (unionList s.same t.same) e.symm,uniqueSize b⟩

#print axioms appendIndependent
#print axioms appendBasis
#print axioms sizeIff
end HistoryAdd
end Envelope
