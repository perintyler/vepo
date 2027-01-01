import RefinePeak
namespace Envelope
namespace HistoryRefine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def Above (k : Nat) (P : Policy) := ∀ v, P v → Mixed v → k≤width v

structure ListAt (k : Nat) (P : Policy) (S : List Word) : Prop where
  part : Part S (Main k P)
  unique : S.Nodup
  apart : ∀ u∈S, ∀ v∈S, Profile u v → u=v
  all : ∀ v, Main k P v → ∃ u∈S, Profile u v

theorem aboveMain (a : Above k P) (p : Targets k P v) :
    ∃ u, Main k P u ∧ Matches u v := by
  obtain ⟨u,q,r⟩ := supply p
  rcases q with b|⟨t,m,l⟩
  · exact ⟨u,b,r⟩
  exact (Nat.not_le_of_lt l (a _ t m)).elim

theorem listOf (a : Above k P) (t : Part S (Targets k P))
    (b : Basis (Targets k P) S) : ListAt k P S := by
  refine ⟨?_,HistoryBasis.distinct b,?_,?_⟩
  · intro v p
    obtain ⟨u,q,r⟩ := aboveMain a (t _ p)
    obtain ⟨x,c,h,_⟩ := mainRequired b q
    have z := HistoryIso.raw (t _ c).1 h
    have e := HistoryIso.apart b c p (HistoryIso.trans (t _ p).1 z r)
    exact e ▸ (isolated (t _ c) q z).1
  · intro u p v q h
    exact HistoryIso.apart b p q (HistoryIso.raw (t _ p).1 h)
  intro v q
  obtain ⟨x,c,h,_⟩ := mainRequired b q
  exact ⟨_,c,h⟩

theorem toBasis (a : Above k P) (s : ListAt k P S) : Basis (Targets k P) S := by
  apply HistoryBasis.sufficient
  · refine ⟨unitLaw.mpr (rawLaw.mpr ?_),includeAll fun _ t => (s.part _ t).1.1⟩
    intro v p m
    obtain ⟨u,h,r⟩ := aboveMain a p
    obtain ⟨x,c,t⟩ := s.all u h
    exact ⟨_,c,HistoryIso.trans m (HistoryIso.raw (s.part _ c).1.1.1 t) r⟩
  intro v p
  refine ⟨(s.part _ p).1.1.1,?_⟩
  intro u q r
  have x := List.mem_of_mem_erase q
  have e := s.apart _ x _ p (isolated (s.part _ x).1.1 (s.part _ p) r).2
  subst u
  exact s.unique.not_mem_erase q

#print axioms aboveMain
#print axioms listOf
#print axioms toBasis
end HistoryRefine
end Envelope
