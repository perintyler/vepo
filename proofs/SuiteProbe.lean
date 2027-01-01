import RangeReplay
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

structure Test where
  word : Word
  label : Nat
  limit : Nat
  deriving Repr, DecidableEq

variable {r : Test}

def Reference (I : Nat → Prop) (G : Row) (r : Test) :=
  Over I r.word ∧ 2≤r.word.length ∧ Best G r.word r.label r.limit

def Pass (H : Row) (r : Test) :=
  ∃ k, Best H r.word r.label k ∧ k≤r.limit

def Intact (H G : Row) (r : Test) :=
  ∀ x ∈ r.word, H x r.label (dist G x r.label)

theorem forced (a : Includes H G) (s : Sum H w c (cost G w c)) :
    ∀ x ∈ w, H x c (dist G x c) := by
  induction w with
  | nil => simp
  | cons y w ih =>
    obtain ⟨i,j,u,v,e⟩ := s
    change dist G y c + cost G w c=i+j at e
    have p := (shortest (show Reach G y c from ⟨_,a _ _ _ u⟩)).2 i (a _ _ _ u)
    have q := lower (monoRows a v)
    intro x m
    rcases List.mem_cons.mp m with rfl|m
    · rwa [show dist G x c=i by omega]
    exact ih (by rwa [show cost G w c=j by omega]) x m

theorem passLaw (a : Includes H G) (b : Reference I G r) :
    Pass H r ↔ Intact H G r := by
  have z := b.2.2
  have e := (unique z (rawCost (show Picks G r.word r.label from ⟨b.2.1,_,z⟩))).2
  constructor
  · rintro ⟨k,p,t⟩
    have d := lower (monoRows a p.1)
    apply forced a
    rw [show cost G r.word r.label=k by omega]
    exact p.1
  intro p
  exact ⟨_,⟨reconstruct p,fun y k t => e ▸ z.2 y k (monoRows a t)⟩,Nat.le_of_eq e.symm⟩

theorem realizeTest (h : Bound I G B) (b : Reference I G r) (T : Nat) :
    ∃ q : Ballot.Stable I B, Ballot.Later T q ∧
      ∀ J, Bound I J B → ∀ p : Ballot.Policy I B, Ballot.sees p J q.val ↔ Pass J r := by
  obtain ⟨o,l,v⟩ := b
  cases r with
  | mk w c m =>
    cases w with
    | nil => simp at l
    | cons x w =>
      have ix := o x List.mem_cons_self
      have ow : Over I w := fun _ t => o _ (List.mem_cons_of_mem _ t)
      obtain ⟨_,_,y,_,_⟩ := v.1
      obtain ⟨q,z,j⟩ := Ballot.query h ix ow (h.row _ _ _ y).2 m (B+T) (by omega)
      exact ⟨⟨q,fun J d p t => (j J d p).trans (j J d t).symm⟩,
        fun i a => Nat.le_trans (by omega) (z i a),j⟩

#print axioms passLaw
#print axioms realizeTest
end Conformance
end Envelope
