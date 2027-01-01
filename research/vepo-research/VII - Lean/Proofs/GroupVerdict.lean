import StarPanelLoss
namespace Envelope
namespace HistoryGroupPanel
open HistoryStarPanel Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m x y : Nat}

abbrev Menu (n m : Nat) := Fin m → Fin n → Bool

def grouped (g : Menu n m) : Panel (vis n) (n+1) (Fin n) (Fin m) Unit :=
  ⟨hist n 0,request,(panel n).ok,fun q j => g q j=true,fun _ _ => .ready⟩

def observe (g : Menu n m) (x : Nat) := Joint.observe (contract (grouped g)) (hist n x)

def column (g : Menu n m) (x : Nat) (q : Fin m) :=
  match x with
  | 0 => false
  | i+1 => if h : i<n then g q ⟨i,h⟩ else false

theorem verdict (g : Menu n m) (x : Nat) (q : Fin m) :
    observe g x q=.verdict (column g x q=false) := by
  change Shared.Answer.verdict (D:=Unit)
    (∀ j : Fin n, g q j=true → passes (panel n) (hist n x) j)=_
  apply congrArg Shared.Answer.verdict
  apply propext
  cases x with
  | zero => simp [pass,column]
  | succ i =>
    simp only [pass,column]
    split
    · next h =>
      constructor
      · intro p
        exact Bool.eq_false_iff.mpr (fun e => p ⟨i,h⟩ e rfl)
      intro p j e d
      have t : j=⟨i,h⟩ := Fin.ext (Nat.succ.inj d.symm)
      rw [t,p] at e
      contradiction
    next h =>
      exact ⟨fun _ => rfl,fun _ j _ e => h (by omega)⟩

theorem same (g : Menu n m) :
    (∀ q, observe g x q=observe g y q) ↔ column g x=column g y := by
  simp only [verdict,Shared.Answer.verdict.injEq,funext_iff]
  simp

#print axioms verdict
#print axioms same
end HistoryGroupPanel
end Envelope
