import BranchThreshold
namespace Envelope
namespace HistoryBranchTest
open HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {m : Nat} {ws : List Word}

def LegalList (n : Nat) (ws : List Word) :=
  ∀ w∈ws, Over (HistoryBranchClass.allowed n) w

def Identifies (f : Pattern n → Word → R) (s : Pattern n) (ws : List Word) :=
  ∀ t, (∀ w∈ws, f s w=f t w) → t=s

def Cert (f : Pattern n → Word → R) (s : Pattern n) (m : Nat) :=
  ∃ ws, LegalList n ws ∧ Identifies f s ws ∧ ws.length≤m

def Solves (f : Pattern n → Word → R) (s : Pattern n) (r : Transcript.Tree Word R Bool) :=
  ∀ t, LegalList n (Transcript.trace (f t) r) ∧ (Transcript.readout (f t) r=true ↔ t=s)

def Accept (f : Pattern n → Word → R) (s : Pattern n) (m : Nat) :=
  ∃ r, Solves f s r ∧ (Transcript.trace (f s) r).length≤m

def Worst (f : Pattern n → Word → R) (s : Pattern n) (m : Nat) :=
  ∃ r, Solves f s r ∧ ∀ t, (Transcript.trace (f t) r).length≤m

theorem certify (p : Accept f s m) : Cert f s m := by
  obtain ⟨r,a,b⟩ := p
  refine ⟨_,(a s).1,?_,b⟩
  intro t h
  exact (a t).2.mp ((Transcript.stable _ _ r h).symm.trans ((a s).2.mpr rfl))

open Classical in
noncomputable def matchAll (g : Word → R) : List Word → Transcript.Tree Word R Bool
  | [] => .stop true
  | w::l => .ask w fun v => if g w=v then matchAll g l else .stop false

theorem matchLaw (g h : Word → R) (l : LegalList n ws) :
    LegalList n (Transcript.trace h (matchAll g ws)) ∧
    (Transcript.trace h (matchAll g ws)).length≤ws.length ∧
    (Transcript.readout h (matchAll g ws)=true ↔ ∀ w∈ws, g w=h w) := by
  induction ws with
  | nil => simp [matchAll,Transcript.trace,Transcript.readout,LegalList]
  | cons w ws ih =>
    have a := l w (by simp)
    have b := ih fun y p => l y (List.mem_cons_of_mem _ p)
    simp only [matchAll,Transcript.trace,Transcript.readout]
    split
    · next e =>
      refine ⟨?_,by simpa using b.2.1,by simp [b.2.2,e]⟩
      intro v m
      rcases List.mem_cons.mp m with rfl|p
      · exact a
      exact b.1 v p
    next e =>
      simp [LegalList,Transcript.trace,Transcript.readout,e]
      exact a

theorem strategy (p : Cert f s m) : Worst f s m := by
  obtain ⟨ws,l,a,b⟩ := p
  refine ⟨matchAll (f s) ws,fun t => ?_,fun t => ?_⟩
  · have h := matchLaw (f s) (f t) l
    exact ⟨h.1,h.2.2.trans ⟨a t,by rintro rfl; simp⟩⟩
  exact Nat.le_trans (matchLaw (f s) (f t) l).2.1 b

theorem general (f : Pattern n → Word → R) (s : Pattern n) (m : Nat) :
    (Worst f s m ↔ Accept f s m) ∧ (Accept f s m ↔ Cert f s m) := by
  have z : Worst f s m → Accept f s m := fun ⟨r,h,b⟩ => ⟨r,h,b s⟩
  exact ⟨⟨z,fun h => strategy (certify h)⟩,certify,fun h => z (strategy h)⟩

#print axioms certify
#print axioms matchLaw
#print axioms strategy
#print axioms general
end HistoryBranchTest
end Envelope
