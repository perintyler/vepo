import BasisCore
namespace Envelope
namespace HistoryBasis
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom Transcript

variable {X : Type} {test : X → Word → Prop} {A : Tree X Bool Bool}

open Classical in
noncomputable def reply (test : X → Word → Prop) (Q : Policy) (q : X) :=
  decide (∀ w, Q w → test q w)

theorem yes {q : X} : reply test Q q=true ↔ ∀ w, Q w → test q w := by
  classical
  simp only [reply,decide_eq_true_eq]

def Correct (test : X → Word → Prop) (P : Policy) (A : Tree X Bool Bool) :=
  ∀ Q, readout (reply test Q) A = true ↔ Implies Q P

def Limit (test : X → Word → Prop) (A : Tree X Bool Bool) (n : Nat) :=
  ∀ Q, (trace (reply test Q) A).length≤n

def Impact (test : X → Word → Prop) (S : List Word) (q : X) (w : Word) :=
  w∈S ∧ reply test (listed S) q≠reply test (listed (S.erase w)) q

theorem flip {q : X} (a : Impact test S q w) :
    ¬test q w ∧ ∀ v∈S, v≠w → test q v := by
  have h : reply test (listed (S.erase w)) q=true := by
    by_cases e : reply test (listed S) q=true
    · exact yes.mpr fun _ m => yes.mp e _ (List.mem_of_mem_erase m)
    cases t : reply test (listed (S.erase w)) q
    · have := a.2
      simp [t,Bool.eq_false_iff.mpr e] at this
    rfl
  have t : ∀ v∈S, v≠w → test q v :=
    fun _ p z => yes.mp h _ ((List.mem_erase_of_ne z).mpr p)
  refine ⟨fun r => a.2 ?_,t⟩
  rw [h]
  apply yes.mpr
  intro v p
  by_cases b : v=w
  · exact b.symm ▸ r
  exact t v p b

theorem exclusive {q : X} (a : Impact test S q w) (b : Impact test S q v) : w=v :=
  Classical.byContradiction fun z => (flip a).1 ((flip b).2 _ a.1 z)

#print axioms yes
#print axioms flip
#print axioms exclusive
end HistoryBasis
end Envelope
