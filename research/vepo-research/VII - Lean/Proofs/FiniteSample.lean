import BasisLaw
namespace Envelope
namespace HistoryFinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis Transcript

def Part (S : List Word) (P : Policy) := ∀ w∈S, P w

def Agreement (test : X → Word → Prop) (qs : List X) (P Q : Policy) :=
  ∀ q∈qs, reply test P q=reply test Q q

def Certificate (test : X → Word → Prop) (qs : List X) (P : Policy) :=
  ∀ Q, Agreement test qs P Q → Implies Q P

theorem sample (P : Policy) (test : X → Word → Prop) (qs : List X) :
    ∃ S, S.length≤qs.length ∧ Part S P ∧ Agreement test qs P (listed S) := by
  induction qs with
  | nil => exact ⟨[],by simp,by simp [Part],by simp [Agreement]⟩
  | cons q qs ih =>
    obtain ⟨S,l,p,a⟩ := ih
    by_cases h : ∀ w, P w → test q w
    · refine ⟨S,by simp only [List.length_cons];omega,p,?_⟩
      intro i u
      rcases List.mem_cons.mp u with rfl|t
      · exact (yes.mpr h).trans (yes.mpr fun w r => h w (p w r)).symm
      exact a _ t
    obtain ⟨w,b,d⟩ := Classical.byContradiction (p:=∃ w, P w ∧ ¬test q w)
      fun z => h fun w t => Classical.byContradiction fun x => z ⟨w,t,x⟩
    have c : Part (w::S) P := by simpa [Part] using And.intro b p
    refine ⟨w::S,by simpa,c,?_⟩
    intro i u
    apply Bool.eq_iff_iff.mpr
    rw [yes,yes]
    refine ⟨fun r v t => r v (c v t),?_⟩
    intro r
    rcases List.mem_cons.mp u with rfl|t
    · exact (d (r w (by simp [listed]))).elim
    rw [← yes (Q:=P) (test:=test) (q:=i)]
    rw [a i t]
    exact yes.mpr fun v e => r v (List.mem_cons_of_mem w e)

variable {qs : List X}

theorem extract (c : Certificate test qs P) :
    ∃ S, S.length≤qs.length ∧ Part S P ∧ Equivalent (listed S) P := by
  obtain ⟨S,l,p,h⟩ := sample P test qs
  exact ⟨S,l,p,c _ h,includeAll p⟩

theorem positivePath {A : Tree X Bool Bool} (a : Correct test P A) :
    Certificate test (trace (reply test P) A) P := by
  intro Q h
  apply (a Q).mp
  rw [← stable _ _ A h]
  exact (a P).mpr (includeAll fun _ p => p)

#print axioms sample
#print axioms extract
#print axioms positivePath
end HistoryFinite
end Envelope
