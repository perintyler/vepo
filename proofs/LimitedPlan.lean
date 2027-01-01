import ForkBudget
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

def Fits (ids : Word) (es : Edges) (i h : Nat) :=
  Acyclic es ∧ ∃ hs : Word, hs.length<h ∧ Covers ids es (i::hs)

def Certifies (ids : Word) (B i h k : Nat) (tests : List Word) :=
  (∀ w∈tests, Over (visible ids) w ∧ 2≤w.length ∧ w.length≤k) ∧
  ∀ es, Fits ids es i h →
    (∀ w∈tests, Exact (expose ids es) (row (visible ids) B i) w) →
    Through (visible ids) (expose ids es) (row (visible ids) B i) k

def short (i h k a : Nat) := decide (k=2 ∨ h=1 ∨ h=2 ∧ a<i)
def group (ids : Word) (i h k : Nat) := ids.filter (short i h k)
def schedule (ids : Word) (i h k : Nat) :=
  panel 2 (group ids i h k) ++ (panel k ids).filter fun w => !w.all (short i h k)
def span (i h k a b : Nat) := if short i h k a && short i h k b then 2 else k

theorem spans (t : 2≤k) : 2≤span i h k a b ∧ span i h k a b≤k := by
  unfold span
  split <;> omega

theorem selected (t : 2≤k) (u : a∈ids) (v : b∈ids) (d : a≠b) :
    ∃ w∈schedule ids i h k, w.Perm (ask a b (span i h k a b)) := by
  unfold schedule span
  split
  · rename_i e
    obtain ⟨l,r⟩ := Bool.and_eq_true_iff.mp e
    obtain ⟨w,p,q⟩ := contains (k:=2) (List.mem_filter.mpr ⟨u,l⟩)
      (List.mem_filter.mpr ⟨v,r⟩) d
    exact ⟨w,List.mem_append_left _ p,q⟩
  rename_i e
  obtain ⟨w,p,q⟩ := contains (k:=k) u v d
  refine ⟨w,List.mem_append_right _ (List.mem_filter.mpr ⟨p,?_⟩),q⟩
  simp only [Bool.not_eq_true',←Bool.not_eq_true,List.all_eq_true]
  intro f
  exact e (Bool.and_eq_true_iff.mpr
    ⟨f a (q.mem_iff.mpr ((supports t).mpr (.inl rfl))),
      f b (q.mem_iff.mpr ((supports t).mpr (.inr rfl)))⟩)

#print axioms selected
end ForkLimited
end Envelope
