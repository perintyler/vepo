import BranchSymbolLaw
namespace Envelope
namespace HistoryBranchTrade
open HistoryBranchSymbols HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {m b : Nat}

def Fits (m b : Nat) (ws : List Word) := ws.length≤m ∧ ws.flatten.length≤b

def Fixed (f : Pattern n → Word → R) (s : Pattern n) (m b : Nat) :=
  ∃ ws, LegalList n ws ∧ Identifies f s ws ∧ Fits m b ws

def Yes (f : Pattern n → Word → R) (s : Pattern n) (m b : Nat) :=
  ∃ r, Solves f s r ∧ Fits m b (Transcript.trace (f s) r)

def Every (f : Pattern n → Word → R) (s : Pattern n) (m b : Nat) :=
  ∃ r, Solves f s r ∧ ∀ t, Fits m b (Transcript.trace (f t) r)

theorem listOfTree (h : Yes f s m b) : Fixed f s m b := by
  obtain ⟨r,a,d⟩ := h
  refine ⟨_,(a s).1,fun t p => ?_,d⟩
  exact (a t).2.mp ((Transcript.stable _ _ r p).symm.trans ((a s).2.mpr rfl))

theorem prefixCost (g h : Word → R) (ws : List Word) :
    (Transcript.trace h (matchAll g ws)).flatten.length ≤ ws.flatten.length := by
  induction ws with
  | nil => exact Nat.le_refl _
  | cons w ws ih =>
    simp only [matchAll,Transcript.trace]
    split
    · simpa using Nat.add_le_add_left ih w.length
    simp [Transcript.trace]

theorem treeOfList (h : Fixed f s m b) : Every f s m b := by
  obtain ⟨ws,l,a,u,v⟩ := h
  refine ⟨matchAll (f s) ws,fun t => ?_,fun t => ?_⟩
  · have p := matchLaw (f s) (f t) l
    exact ⟨p.1,p.2.2.trans ⟨a t,by rintro rfl; simp⟩⟩
  exact ⟨Nat.le_trans (matchLaw (f s) (f t) l).2.1 u,Nat.le_trans (prefixCost _ _ _) v⟩

theorem same (f : Pattern n → Word → R) (s : Pattern n) (m b : Nat) :
    (Every f s m b ↔ Yes f s m b) ∧ (Yes f s m b ↔ Fixed f s m b) := by
  have h : Every f s m b → Yes f s m b := fun ⟨r,a,d⟩ => ⟨r,a,d s⟩
  exact ⟨⟨h,fun z => treeOfList (listOfTree z)⟩,listOfTree,fun z => h (treeOfList z)⟩

theorem dropCost (h : Fixed f s m b) : Cert f s m := by
  obtain ⟨ws,a,c,u,_⟩ := h
  exact ⟨ws,a,c,u⟩

#print axioms listOfTree
#print axioms prefixCost
#print axioms treeOfList
#print axioms same
#print axioms dropCost
end HistoryBranchTrade
end Envelope
