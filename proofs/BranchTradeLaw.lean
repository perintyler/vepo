import BranchTradeReduced
namespace Envelope
namespace HistoryBranchTrade
open HistoryBranchSymbols HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {m b : Nat}

theorem redLaw (s : Pattern n) (m b : Nat) :
    Fixed HistoryBranchAdaptive.answers s m b ↔ (codes s).length≤m ∧ bill s≤b := by
  constructor
  · intro h
    have a := (same _ _ _ _).2.mpr h
    obtain ⟨r,d,u,_⟩ := a
    have k := HistoryBranchAdaptive.cost (s:=s) r d
    exact ⟨Nat.le_trans k u,jointCost (stronger h fun _ _ e => congrArg (fun x => x.2.2) e)⟩
  rintro ⟨p,q⟩
  refine ⟨red s,?_,redIdentifies s,?_⟩
  · intro w h
    rcases List.mem_append.mp h with a|a
    · obtain ⟨i,_,rfl⟩ := List.mem_map.mp a
      exact allowedPair i
    exact safe s false w a
  rw [Fits,(redCost s).1,(redCost s).2]
  exact ⟨p,q⟩

def Exact (f : Pattern n → Word → R) (s : Pattern n) (m b : Nat) (p : Prop) :=
  (Every f s m b ↔ Yes f s m b) ∧ (Yes f s m b ↔ p)

theorem derive {p : Prop} (h : Fixed f s m b ↔ p) : Exact f s m b p :=
  ⟨(same _ _ _ _).1,(same _ _ _ _).2.trans h⟩

theorem law (s : Pattern n) (m b : Nat) :
    Exact HistoryBranchAdaptive.answers s m b ((codes s).length≤m ∧ bill s≤b) ∧
    Exact HistoryBranchRaw.raw s m b (budget s≤m ∧ bill s≤b) ∧
    Exact answer s m b (Region s m b) :=
  ⟨derive (redLaw s m b),derive (rawLaw s m b),derive ⟨necessity,success⟩⟩

#print axioms redLaw
#print axioms derive
#print axioms law
end HistoryBranchTrade
end Envelope
