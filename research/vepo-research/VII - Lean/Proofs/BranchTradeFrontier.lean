import BranchTradeRaw
namespace Envelope
namespace HistoryBranchTrade
open HistoryBranchSymbols HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {m b : Nat}

theorem stronger (h : Fixed f s m b)
    (p : ∀ t w, answer s w=answer t w → f s w=f t w) : Fixed answer s m b := by
  obtain ⟨ws,l,u,c⟩ := h
  exact ⟨ws,l,fun t e => u t (fun w v => p t w (e w v)),c⟩

theorem jointCost (h : Fixed answer s m b) : bill s≤b := by
  obtain ⟨ws,l,u,_,v⟩ := h
  exact Nat.le_trans (HistoryBranchSymbols.lower l (necessary u)) v

theorem rawJoint (h : Fixed HistoryBranchRaw.raw s m b) : Fixed answer s m b :=
  stronger h fun _ _ e => congrArg (fun x => x.2.1) e

theorem rawLaw (s : Pattern n) (m b : Nat) :
    Fixed HistoryBranchRaw.raw s m b ↔ budget s≤m ∧ bill s≤b :=
  ⟨fun h => ⟨needed (dropCost h),jointCost (rawJoint h)⟩,fun ⟨p,q⟩ => rawUpper p q⟩

def Region (s : Pattern n) (m b : Nat) :=
  (budget s≤m ∧ bill s≤b) ∨ (Single s ∧ 1≤m ∧ 2*n+1≤b)

theorem success (h : Region s m b) : Fixed answer s m b := by
  rcases h with ⟨a,c⟩|⟨⟨i,p⟩,a,c⟩
  · exact rawJoint (rawUpper a c)
  have z : s=point i := by
    funext j
    apply Bool.eq_iff_iff.mpr
    simp [point,p]
  subst s
  refine ⟨[HistoryBranchJoint.probe (point i)],?_,pointProbe i,a,?_⟩
  · intro w d
    obtain rfl := List.mem_singleton.mp d
    exact permitted _ _
  simpa [lengthProbe] using c

theorem necessity (h : Fixed answer s m b) : Region s m b := by
  by_cases a : budget s≤m
  · exact .inl ⟨a,jointCost h⟩
  obtain ⟨ws,l,u,v,r⟩ := h
  match ws with
  | [] =>
    have z := zeroWidth u
    subst n
    simp [budget,steps,side] at a
  | [w] =>
    have o := l w (by simp)
    have p : ¬∃ d, s=sameBit n d := by
      rintro ⟨d,rfl⟩
      exact a (Nat.le_trans (uniform n d) v)
    obtain ⟨i,d⟩ := (one o u).resolve_right p
    have z : s=point i := by
      funext j
      apply Bool.eq_iff_iff.mpr
      simp [point,d]
    have q : ∃ j : Fin n, j≠i := by
      apply Classical.byContradiction
      intro e
      exact p ⟨true,funext fun j => (d j).mpr (Classical.byContradiction fun t => e ⟨j,t⟩)⟩
    obtain ⟨j,y⟩ := q
    refine .inr ⟨⟨i,d⟩,v,?_⟩
    rw [z] at u
    exact Nat.le_trans (shortest y o u) (by simpa using r)
  | _::_::_ =>
    have h := stepsLe s true
    have q := stepsLe s false
    simp only [List.length_cons] at v
    unfold budget at a
    omega

#print axioms stronger
#print axioms jointCost
#print axioms rawJoint
#print axioms rawLaw
#print axioms success
#print axioms necessity
end HistoryBranchTrade
end Envelope
