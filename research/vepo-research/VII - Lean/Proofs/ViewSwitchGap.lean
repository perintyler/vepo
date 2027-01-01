import ViewSwitchSafe
namespace Cache
namespace ViewShared
open ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {p : View K E → List K} {D : Label X E Nat}

def err : Event Nat Unit := (.error (),false)
def mainTrace := [a0,err,a1]
def added := [a0,err]
def oldSet := corpus [mainTrace]
def newSet := corpus [added]

def cutOff (q _ : List (Event Nat Unit)) := if q.length<2 then 2 else 0

def quick (q y : List (Event Nat Unit)) :=
  let d := cutOff q y
  old id d (dispatch [mainTrace] id d id (observe id d [] mainTrace)) q y

theorem quickEq : quick=mixed oldSet id mainTrace cutOff := by
  funext q y
  unfold quick
  simp only [ViewIndex.correct]
  rfl

theorem fixedOK : depths [mainTrace] [added] id mainTrace SingletonTrace.enough=[0,1,2,3] := by
  decide +kernel

theorem cutsOK : Good oldSet newSet id mainTrace SingletonTrace.enough cutOff := by
  intro q y _
  apply (ViewInterval.law (ts:=[mainTrace]) (us:=[added]) (w:=mainTrace)
    (by simp)).mp
  rw [fixedOK]
  unfold cutOff
  split <;> decide

theorem collision :
    quick [a0] [err]=quick [] mainTrace ∧
    quick [a0,err] []=quick [a0,err] [a1] := by
  exact ⟨rfl,rfl⟩

theorem impossible (c : Cap Nat) :
    ¬∃ u, Follows (union oldSet newSet) (mixed oldSet id mainTrace cutOff) id c u := by
  rw [← quickEq]
  rintro ⟨u,p⟩
  have a : oldSet mainTrace := List.mem_cons_self
  have b : newSet added := List.mem_cons_self
  have t : 0 ∈ u (quick [a0,err] [a1]) := (p.2.2 [a0,err] a1 [] (.inl a)).1
  rw [← collision.2] at t
  have h := (p.2.2 [a0] err [] (.inr b)).2 0 t
  rw [collision.1,p.1 _ (.inl a)] at h
  rcases h with h|h <;> cases h

#print axioms quickEq
#print axioms fixedOK
#print axioms cutsOK
#print axioms collision
#print axioms impossible
end ViewShared
end Cache
