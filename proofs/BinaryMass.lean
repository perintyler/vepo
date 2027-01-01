import IfaceLaw
namespace Envelope
namespace HistoryBinary
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

def Valid (w : Word) (d : Nat) := ∀ i, w.length ∣ d*w.count i

def copiesOf (w : Word) (d i : Nat) := d*w.count i/w.length

def represent (w : Word) (d : Nat) :=
  w.eraseDups.flatMap fun i => List.replicate (copiesOf w d i) i

theorem atLabel (f : Nat → Nat) (h : w.Nodup) :
    (w.flatMap fun j => List.replicate (f j) j).count i = if i∈w then f i else 0 := by
  induction w with
  | nil => simp
  | cons x w ih =>
    obtain ⟨p,t⟩ := List.nodup_cons.mp h
    rw [List.flatMap_cons,List.count_append,List.count_replicate,ih t]
    by_cases b : x=i
    · subst i;simp [p]
    simp [b,Ne.symm b]

theorem count (w : Word) (d i : Nat) : (represent w d).count i=copiesOf w d i := by
  rw [represent,atLabel _ (Arms.distinct _)]
  by_cases t : i∈w
  · simp [t]
  simp [t,copiesOf,List.count_eq_zero_of_not_mem t]

theorem lengthOf (p : 0<w.length) (t : ∀ i, w.length*v.count i=d*w.count i) :
    v.length=d := by
  have u : (FixedProbe.many v w.length).Perm (FixedProbe.many w d) := by
    rw [List.perm_iff_count]
    intro i
    rw [countMany,countMany,t]
  have := u.length_eq
  rw [FixedProbe.copies,FixedProbe.copies,Nat.mul_comm d] at this
  exact Nat.eq_of_mul_eq_mul_left p this

theorem realize (p : 0<w.length) (a : Valid w d) :
    (represent w d).length=d ∧ Ratio (represent w d) w := by
  have e : ∀ i, w.length*(represent w d).count i=d*w.count i := by
    intro i
    rw [count,copiesOf,Nat.mul_div_cancel' (a i)]
  have b := lengthOf p e
  exact ⟨b,fun i => by rw [b,e]⟩

theorem exactSize (p : 0<w.length) :
    Valid w d ↔ ∃ v : Word, v.length=d ∧ Ratio v w := by
  refine ⟨fun a => ⟨_,realize p a⟩,?_⟩
  rintro ⟨v,rfl,t⟩ i
  exact ⟨v.count i,(t i).symm⟩

#print axioms count
#print axioms lengthOf
#print axioms realize
#print axioms exactSize
end HistoryBinary
end Envelope
