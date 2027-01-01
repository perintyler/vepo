import BinaryCapLaw
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

def word (a b : Nat) := List.replicate a 0 ++ List.replicate b 1

theorem len (a b : Nat) : (word a b).length=a+b := by simp [word]

theorem atZero (a b : Nat) : (word a b).count 0=a := by simp [word,List.count_replicate]

theorem atOne (a b : Nat) : (word a b).count 1=b := by simp [word,List.count_replicate]

theorem both (p : 0<a) (q : 0<b) : Mixed (word a b) :=
  ⟨0,List.count_pos_iff.mp (by rwa [atZero]),1,List.count_pos_iff.mp (by rwa [atOne]),by decide⟩

theorem onlyTwo (t : i∈word a b) : i=0 ∨ i=1 := by
  simp [word] at t
  omega

theorem smallWidth (a b : Nat) : width (word a b)≤2 := by
  apply overCap (I:=members [0,1]) (HistoryInterface.capLaw.mpr (by decide))
  exact fun _ p => by simpa [members] using onlyTwo p

theorem support (h : Mixed v) (t : ∀ i∈v, i=0 ∨ i=1) : 0∈v ∧ 1∈v := by
  obtain ⟨x,p,y,q,d⟩ := h
  rcases t x p with rfl|rfl <;> rcases t y q with rfl|rfl <;> grind

theorem binaryFace (h : Face (word a b) v) (m : Mixed v) :
    (v.Perm (word a b)) ∨ v.Perm (word 1 1) := by
  have t : ∀ i∈v, i=0 ∨ i=1 := fun _ p => onlyTwo (subset h p)
  obtain ⟨x,y⟩ := support m t
  rcases h with rfl|⟨f,rfl⟩
  · exact .inl (List.Perm.refl _)
  apply Or.inr
  apply (List.perm_ext_iff_of_nodup (List.filter_sublist.nodup (Arms.distinct _)) (by decide)).mpr
  intro i
  constructor
  · intro e
    simpa [word] using t i e
  intro s
  simp [word] at s
  rcases s with rfl|rfl <;> assumption

#print axioms both
#print axioms smallWidth
#print axioms binaryFace
end HistorySplit
end Envelope
