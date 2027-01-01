import ObligationTrace
namespace Cache
namespace Obligation
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def takeKey (x b : Bool) : Event Bool Unit := (.ok x,b)

def left := [takeKey true false,takeKey false false,takeKey true true]
def right := [takeKey false false,takeKey false false]
def two (t : List (Event Bool Unit)) := t=left ∨ t=right

def forget : Label Bool Unit Nat
  | [],_ => 0
  | [e],_ => if e.1.toOption=some true then 1 else 2
  | _::_::r,_ => r.length+3

theorem feasible : Belief.Feasible Belief.one two := by
  have a : Fits Belief.one [true] := by simp [Fits,Belief.one]
  have b : Fits Belief.one [] := by simp [Fits,Belief.one]
  rintro _ (rfl|rfl)
  · refine .step (post:=[true]) True.intro ?_ a
      (.step True.intro (fun _ h => .inl h) a
        (.step (post:=[]) (List.mem_singleton_self _) (by simp [Allowed]) b .stop))
    simp [Allowed,takeKey]
  exact .step True.intro (by simp [Allowed]) b
    (.step True.intro (by simp [Allowed]) b .stop)

theorem blocked (dst : Cap Bool) :
    ¬∃ u, Follows two forget id dst u := by
  rw [criterion]
  rintro ⟨_,c,_⟩
  have m : Forced (Edges two forget id) 3 true :=
    .hit ⟨[takeKey true false,takeKey false false],takeKey true true,[],.inl rfl,
      rfl,rfl,(rfl : forget _ _ = 4)⟩
  have b : Forced (Edges two forget id) 2 true := .back
    (e:=takeKey false false) ⟨[takeKey false false],takeKey false false,[],.inr rfl,
      rfl,rfl,rfl⟩ (by simp [takeKey]) m
  have a : Forced (Edges two forget id) 0 true := .back
    (e:=takeKey false false) ⟨[],takeKey false false,[takeKey false false],.inr rfl,
      rfl,rfl,rfl⟩ (by simp [takeKey]) b
  exact c _ ⟨right,.inr rfl,rfl⟩ _ a

#print axioms feasible
#print axioms blocked
end Obligation
end Cache
