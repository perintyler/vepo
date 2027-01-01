import BasisReply
namespace Envelope
namespace HistoryBasis
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom Transcript

variable {X : Type} {test : X → Word → Prop} {A : Tree X Bool Bool}

open Classical in
noncomputable def tag (test : X → Word → Prop) (S : List Word) (q : X) : Word :=
  if h : ∃ w, Impact test S q w then h.choose else []

theorem label {q : X} (a : Impact test S q w) : tag test S q=w := by
  have t : ∃ u, Impact test S q u := ⟨_,a⟩
  unfold tag
  rw [dite_eq_left t]
  exact exclusive t.choose_spec a

theorem lower (b : Basis P S) (r : Correct test P A) :
    S.length ≤ (trace (reply test (listed S)) A).length := by
  apply Transcript.count _ (fun w => reply test (listed (S.erase w))) _ _
    (tag test S) (distinct b) (fun _ _ p t => label ⟨p,t⟩)
  intro w p e
  exact b.essential w p ((r _).mp (e ▸ (r _).mpr b.same.1))

theorem budget (b : Basis P S) (r : Correct test P A) (l : Limit test A n) :
    S.length≤n := Nat.le_trans (lower b r) (l _)

#print axioms label
#print axioms lower
#print axioms budget
end HistoryBasis
end Envelope
