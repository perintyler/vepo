import IsoUniform
namespace Envelope
namespace HistoryIso
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

theorem raw (m : Mixed u) (t : Profile u v) : Matches u v := by
  obtain ⟨f,_,r⟩ := t
  exact ⟨_,.inl rfl,m,f,r⟩

theorem lift (m : Mixed v) (e : width u=width v) (r : Matches u v)
    (q : Uniform v → Uniform u) : Profile u v := by
  obtain ⟨w,t,b,f,p⟩ := r
  by_cases x : w=u
  · subst w
    exact ⟨f,injective e (onto b p),p⟩
  have h := reduced e t b p x
  subst w
  have n := injective ((dedupWidth u).trans e) (onto b p)
  have z := q (sameSet (Arms.distinct _) b m n p)
  refine ⟨f,fun i a j c => n i (List.mem_eraseDups.mpr a) j (List.mem_eraseDups.mpr c),?_⟩
  have y := push (u:=u) (v:=u.eraseDups) (fun i => (z i).symm) f
  exact chain (by simpa using positive b) y p

theorem either (a : Mixed u) (m : Mixed v) (e : width u=width v) :
    Matches u v ↔ Profile u v ∨ Uniform v := by
  constructor
  · intro r
    by_cases b : Uniform v
    · exact .inr b
    exact .inl (HistoryIso.lift m e r fun c => (b c).elim)
  rintro (p|z)
  · exact raw a p
  exact generate m (by have := mixedLaw.mpr m;omega) (Nat.le_of_eq e.symm) z

theorem bothWays (a : Mixed u) (m : Mixed v) :
    (Matches u v ∧ Matches v u) ↔ Profile u v := by
  constructor
  · rintro ⟨p,q⟩
    have e := Nat.le_antisymm (supportLe q) (supportLe p)
    apply HistoryIso.lift m e p
    intro t
    exact ((either m a e.symm).mp q).elim (fun h => uniformOf a t h m) id
  exact fun h => ⟨raw a h,raw m (reverse a m h)⟩

theorem strict (a : Mixed u) (m : Mixed v) (e : width u=width v) :
    (Matches u v ∧ ¬Matches v u) ↔ ¬Uniform u ∧ Uniform v := by
  constructor
  · rintro ⟨t,b⟩
    refine ⟨fun p => b ((either m a e.symm).mpr (.inr p)),?_⟩
    exact ((either a m e).mp t).resolve_left (fun r => b (raw m (reverse a m r)))
  rintro ⟨t,b⟩
  exact ⟨(either a m e).mpr (.inr b),fun r =>
    t (((either m a e.symm).mp r).elim (fun p => uniformOf a b p m) id)⟩

#print axioms lift
#print axioms either
#print axioms bothWays
#print axioms strict
end HistoryIso
end Envelope
