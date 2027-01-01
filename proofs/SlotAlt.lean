import SlotRival
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

abbrev alt (q : Question ids T) (hs : Word) (B i x y : Nat) :=
  Path q.ext (expose ids (road ids hs B i x y))

variable (r : Route ids hs B i h T x y)
include r

theorem greater (s : Domain ids B i h) :
    ForkPool.sub (ForkExit.base q B i) (alt q hs B i x y) := by
  apply monotone
  rw [model (world s)]
  rintro c a n ⟨v,⟨rfl,rfl⟩|⟨_,rfl,rfl⟩⟩
  · exact ⟨v,.start⟩
  exact ⟨v,.step .start (List.mem_append_left _ (RankedFork.edge.mpr ⟨r.lt,v,rfl⟩))⟩

theorem shift (s : Space ids B i h z j) (p : ForkExit.separates q B i h) :
    ¬Exact (ForkExit.base q B i) (alt q hs B i x y) q.word ∨
    ¬Exact (ForkExit.base q B i) (alt q hs B i x y) (ForkExit.kept q B i) := by
  apply Classical.byContradiction
  intro a
  apply p _ ⟨smallRoad r,boundRoad r⟩ (badRoad r s.toDomain)
  exact ⟨(ForkToll.stable s r.lowT p (boundRoad r) (greater r s.toDomain)).symm,
    Classical.byContradiction fun d => a (.inl d),
    Classical.byContradiction fun d => a (.inr d)⟩

def proxy (hs : Word) (x c : Nat) := if c∈hs then x else c
def deduct (hs : Word) (c : Nat) := if c∈hs then 1 else 0

theorem old (d : c≠y) (p : expose ids (road ids hs B i x y) a c n) :
    ∃ m, expose ids (graph ids B i) a (proxy hs x c) m ∧ m+deduct hs c≤n := by
  obtain ⟨u,t⟩ := p
  by_cases b : a=c
  · subst c
    have v : a∉hs := fun l => (atRank.mp (r.available l)).2.2 u
    simp only [proxy,deduct,ite_eq_right v]
    exact ⟨0,⟨u,.start⟩,by omega⟩
  have l : 0<n := by cases t <;> simp_all
  by_cases f : c=i
  · subst c
    have v : i∉hs := fun l => (atRank.mp (r.available l)).2.1 rfl
    simp only [proxy,deduct,ite_eq_right v]
    exact ⟨1,⟨u,.step .start (RankedFork.edge.mpr ⟨r.lt,u,rfl⟩)⟩,by omega⟩
  obtain ⟨e,v,_⟩ := origin r u f t b
  have g : c∈hs := (List.mem_append.mp v).resolve_right fun z => d (List.mem_singleton.mp z)
  simp only [proxy,deduct,ite_eq_left g]
  exact ⟨0,⟨u,e ▸ Walk.start⟩,by omega⟩

#print axioms shift
#print axioms old
end ForkSlots
end Envelope
