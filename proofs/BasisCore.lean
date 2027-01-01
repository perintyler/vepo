import AtomLaw
import Transcript
namespace Envelope
namespace HistoryBasis
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom Transcript

abbrev Policy := Word → Prop
def listed (S : List Word) : Policy := fun w => w∈S
abbrev Implies (Q P : Policy) := Dominates UnitRows Q P

def Equivalent (Q P : Policy) := Implies Q P ∧ Implies P Q

structure Basis (P : Policy) (S : List Word) : Prop where
  same : Equivalent (listed S) P
  essential : ∀ w∈S, ¬Implies (listed (S.erase w)) P

theorem compose (a : Implies Q R) (b : Implies R P) : Implies Q P :=
  fun I H G B h g x y r => b I H G B h g x y (a I H G B h g x y r)

theorem includeAll (t : ∀ w, P w → Q w) : Implies Q P :=
  fun _ _ _ _ _ _ _ _ r w p => r w (t w p)

theorem byLength (T : List Word) : ∃ S, S.Sublist T ∧ Basis (listed T) S := by
  have r : Implies (listed T) (listed T) := includeAll fun _ p => p
  obtain ⟨n,⟨S,t,a,e⟩,l⟩ := least
    (p:=fun n => ∃ S, S.Sublist T ∧ Implies (listed S) (listed T) ∧ S.length=n)
    ⟨_,T,List.Sublist.refl _,r,rfl⟩
  refine ⟨S,t,⟨a,includeAll fun _ p => t.subset p⟩,?_⟩
  intro w f u
  have p := l _ ⟨_,List.erase_sublist.trans t,u,rfl⟩
  rw [List.length_erase_of_mem f] at p
  have := List.length_pos_of_mem f
  omega

theorem nodupIf (h : ∀ w∈S, w∉S.erase w) : S.Nodup := by
  induction S with
  | nil => simp
  | cons w S ih =>
    refine List.nodup_cons.mpr ⟨by simpa using h w (by simp),ih ?_⟩
    intro v p r
    have e : w≠v := by
      rintro rfl
      simpa [p] using h w (by simp)
    apply h v (by simp [p])
    simp [e,r]

theorem distinct (b : Basis P S) : S.Nodup := by
  apply nodupIf
  intro w p t
  apply b.essential w p
  apply compose _ b.same.1
  apply includeAll
  intro v m
  by_cases e : v=w
  · exact e.symm ▸ t
  exact (List.mem_erase_of_ne e).mpr m

#print axioms byLength
#print axioms distinct
end HistoryBasis
end Envelope
