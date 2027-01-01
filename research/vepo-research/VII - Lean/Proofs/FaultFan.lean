import BasisLaw
import ReplyQueue
namespace Envelope
namespace HistoryFault
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {f e : Nat} {r : X → Bool} {alt : Word → X → Bool} {A : ReplyCost.Tree X} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryBasis ReplyCost

def Disjoint (r : X → Bool) (alt : Word → X → Bool) (S : List Word) :=
  ∀ q, ∀ w∈S, ∀ v∈S, r q≠alt w q → r q≠alt v q → w=v

noncomputable def bit (test : X → Word → Prop) (Q : Policy) (q : X) :=
  !(reply test Q q)

def Robust (test : X → Word → Prop) (P : Policy) (A : Tree X) (f e n : Nat) :=
  ∀ Q, ∀ b : Bool, (b=true ↔ Implies Q P) → safe (bit test Q) b A f e n

theorem adversaries (b : Basis P S) (t : Robust test P A f e n) :
    let r := bit test (listed S)
    let alt := fun w => bit test (listed (S.erase w))
    safe r true A f e n ∧ (∀ w∈S, safe (alt w) false A f e n) ∧ Disjoint r alt S := by
  refine ⟨t _ _ (by simp [b.same.1]),fun w p => t _ _ (by simp [b.essential w p]),?_⟩
  intro q w p v u a d
  exact exclusive (test:=test) (q:=q) (S:=S)
    ⟨p,fun h => a (congrArg Bool.not h)⟩ ⟨u,fun h => d (congrArg Bool.not h)⟩

theorem copies (d : Disjoint r alt S) (m : Nat) :
    Disjoint r alt (queue S m) := by
  have s : queue S m ⊆ S := by
    intro x p
    obtain ⟨y,t,v⟩ := List.mem_flatMap.mp p
    exact (List.mem_replicate.mp v).2.symm ▸ t
  exact fun q w p v t => d q w (s p) v (s t)

#print axioms adversaries
#print axioms copies
end HistoryFault
end Envelope
