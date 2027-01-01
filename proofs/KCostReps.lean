import KCostPool
namespace Envelope
namespace HistoryKCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso

structure Reps (k d : Nat) (S : List Word) : Prop where
  part : Part S (Top k d)
  unique : S.Nodup
  apart : ∀ u∈S, ∀ v∈S, Profile u v → u=v
  all : ∀ v, Top k d v → ∃ u∈S, Profile u v

theorem fromBasis (a : Part S (Pool k d)) (b : Basis (Pool k d) S) : Reps k d S := by
  have gen := rawLaw.mp (unitLaw.mp b.same.1)
  refine ⟨?_,HistoryBasis.distinct b,?_,?_⟩
  · intro v p
    obtain ⟨u,h,r⟩ := supplied (a v p)
    obtain ⟨x,c,t⟩ := gen u (toPool h) h.1
    have e := HistoryIso.apart b c p (HistoryIso.trans (a v p).1 t r)
    exact e ▸ (forced (a _ c) h t).1
  · intro u p v q r
    exact HistoryIso.apart b p q (HistoryIso.raw (a _ p).1 r)
  intro v h
  obtain ⟨x,c,t⟩ := gen v (toPool h) h.1
  exact ⟨_,c,(forced (a _ c) h t).2⟩

theorem basisOf (s : Reps k d S) : Basis (Pool k d) S := by
  apply HistoryBasis.sufficient
  · refine ⟨unitLaw.mpr (rawLaw.mpr ?_),includeAll fun _ t => toPool (s.part _ t)⟩
    intro v p m
    obtain ⟨u,h,r⟩ := supplied p
    obtain ⟨x,c,t⟩ := s.all u h
    exact ⟨_,c,HistoryIso.trans m (HistoryIso.raw (s.part _ c).1 t) r⟩
  intro v p
  refine ⟨(s.part _ p).1,?_⟩
  intro u q r
  have a := List.mem_of_mem_erase q
  have e := s.apart _ a _ p (forced (toPool (s.part _ a)) (s.part _ p) r).2
  subst u
  exact s.unique.not_mem_erase q

theorem existsReps (k d : Nat) : ∃ S, Reps k d S := by
  obtain ⟨S,a,b⟩ := existsList k d
  exact ⟨S,fromBasis a b⟩

theorem small (s : Reps k d S) (p : w∈S) : Fits k (members w) :=
  HistoryInterface.capLaw.mpr (toPool (s.part _ p)).2.1

#print axioms fromBasis
#print axioms basisOf
#print axioms existsReps
#print axioms small
end HistoryKCost
end Envelope
