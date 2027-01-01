import FaultFan
namespace Envelope
namespace HistoryFault
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {f e : Nat} {r : X → Bool} {alt : Word → X → Bool} {A : ReplyCost.Tree X} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryBasis ReplyCost

variable {q : X} {next : Option Bool → Tree X}

def Still (alt : Word → X → Bool) (S : List Word) (A : Tree X) (e n : Nat) :=
  ∀ w∈S, safe (alt w) false A (S.count w-1) e n

theorem advance (d : Disjoint r alt S) (v : Still alt S (.ask q next) e n) :
    ∃ T : List Word, T⊆S ∧ S.length≤T.length+1 ∧
      Still alt T (next (some (r q))) e (n-1) := by
  by_cases a : ∃ w∈S, r q≠alt w q
  · obtain ⟨w,p,t⟩ := a
    refine ⟨S.erase w,List.erase_sublist.subset,by rw [List.length_erase_of_mem p];omega,?_⟩
    intro y u
    by_cases z : y=w
    · subst y
      have l := List.count_pos_iff.mpr u
      rw [List.count_erase_self] at l ⊢
      exact spend (v _ p) t l
    rw [List.count_erase_of_ne z]
    have h := List.mem_of_mem_erase u
    exact step (v _ h) (Classical.byContradiction fun b => z (d q _ h _ p b t))
  exact ⟨S,List.Subset.refl _,by omega,fun w p =>
    step (v w p) (Classical.byContradiction fun b => a ⟨w,p,b⟩)⟩

theorem many (d : Disjoint r alt S) (l : 0<S.length) (u : safe r true A f e n)
    (v : Still alt S A e n) : S.length+f+e≤n := by
  induction A generalizing S n with
  | stop x =>
    obtain ⟨w,p⟩ := List.exists_mem_of_ne_nil S (by intro t;subst S;simp at l)
    have := v w p
    simp [safe] at u this
    simp [u] at this
  | ask q next ih =>
    by_cases s : S.length=1
    · obtain ⟨w,p⟩ := List.exists_mem_of_ne_nil S (by intro t;subst S;simp at l)
      have := pair u (v _ p)
      omega
    obtain ⟨T,b,z,t⟩ := advance d v
    rw [safe] at u
    have a : Disjoint r alt T := fun i x p y g => d i x (b p) y (b g)
    have := ih _ a (by omega) u.2.1 t
    omega

#print axioms advance
#print axioms many
end HistoryFault
end Envelope
