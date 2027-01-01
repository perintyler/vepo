import LadderFields
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def free (ids : Word) (i T : Nat) := (List.range T).filter fun x => x≠i ∧ x∉ids

def capacity (ids : Word) (h T : Nat) := min h (T-ids.length)

theorem atRank : x∈free ids i T ↔ x<T ∧ x≠i ∧ x∉ids := by simp [free]

theorem distinct : (free ids i T).Nodup := List.nodup_range.sublist List.filter_sublist

theorem size (s : Domain ids B i h) (l : B≤T) :
    ids.length+1+(free ids i T).length=T := by
  let w := (i::ids)++free ids i T
  have a : w.Nodup := by
    refine List.nodup_append.mpr ⟨List.nodup_cons.mpr ⟨s.invisible,s.clean⟩,distinct,?_⟩
    rintro x u _ v rfl
    exact (List.mem_cons.mp u).elim (atRank.mp v).2.1 (atRank.mp v).2.2
  have b : w⊆List.range T := by
    intro x p
    apply List.mem_range.mpr
    rcases List.mem_append.mp p with p|p
    · rcases List.mem_cons.mp p with rfl|p
      · exact Nat.lt_of_lt_of_le s.pos l
      exact Nat.lt_of_lt_of_le (s.low _ p) l
    exact (atRank.mp p).1
  have c : List.range T⊆w := by
    intro x p
    simp only [w,List.mem_append,List.mem_cons,atRank]
    have := List.mem_range.mp p
    grind
  simpa only [w,List.length_append,List.length_cons,List.length_range] using Nat.le_antisymm (a.length_le_of_subset b) (List.nodup_range.length_le_of_subset c)

theorem shrink (s : Domain ids B i h) (l : B≤T) :
    Domain ids B i (capacity ids h T) := by
  have := size s l
  have := s.slots
  exact {s with slots:=by unfold capacity;omega}

def inside (es : Edges) (T : Nat) := es.filter fun e => e.2<T

theorem exposeInside (g : Bound (visible ids) (expose ids es) T) :
    expose ids (inside es T)=expose ids es := by
  funext x y n
  apply propext
  refine ⟨fun r => ⟨r.1,Interval.more List.filter_sublist.subset r.2⟩,?_⟩
  rintro ⟨u,p⟩
  refine ⟨u,?_⟩
  induction p with
  | start => exact .start
  | step t e ih =>
    exact .step ih (List.mem_filter.mpr ⟨e,decide_eq_true (g.row _ _ _ ⟨u,.step t e⟩).2⟩)

#print axioms size
#print axioms shrink
#print axioms exposeInside
end ForkSlots
end Envelope
