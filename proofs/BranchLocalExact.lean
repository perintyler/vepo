import BranchLocalList
namespace Envelope
namespace HistoryBranchLocal
open HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

theorem pinnedFlip (h : Pinned s (toggled s i) u) : u=s ∨ u=toggled s i := by
  have a (j : Fin n) (p : j≠i) : u j=s j := fixed h (by simp [toggled,p])
  by_cases b : u i=s i
  · exact .inl (funext fun j => by by_cases d : j=i; exact d ▸ b; exact a j d)
  right
  funext j
  by_cases d : j=i
  · subst j
    cases p : u i <;> cases q : s i <;> simp_all [toggled]
  simp [toggled,d,a j d]

theorem pinnedSwap (h : Pinned s t u) (b : Swap s t) : u=s ∨ u=t := by
  obtain ⟨⟨i,p,q⟩,⟨j,a,c⟩⟩ := b
  have d := opposite h (i:=i) (j:=j) (by simp [p,q]) (by simp [a,c]) (by simp [p,a])
  have v (k : Fin n) (z : s k≠t k) (w : s k=true) : u k=u i := by
    have e := opposite h z (j:=j) (by simp [a,c]) (by simp [w,a])
    cases r : u j <;> simp_all
  have y (k : Fin n) (z : s k≠t k) (w : s k=false) : u k=u j := by
    have e := opposite h z (j:=i) (by simp [p,q]) (by simp [w,p])
    cases r : u i <;> simp_all
  cases r : u i
  · right
    funext k
    by_cases z : s k=t k
    · exact (fixed h z).trans z
    cases w : s k
    · rw [y k z w];simp_all
    rw [v k z w];simp_all
  left
  funext k
  by_cases z : s k=t k
  · exact fixed h z
  cases w : s k
  · rw [y k z w];simp_all
  rw [v k z w];exact r

theorem fiber (c : Channel f) (p : Required s t) :
    EqualOn f s u (panel s t) ↔ u=s ∨ u=t := by
  rw [panelLaw c]
  constructor
  · intro h
    rcases p with ⟨i,rfl⟩|b
    · exact pinnedFlip h
    exact pinnedSwap h b
  rintro (rfl|rfl) <;> simp [Pinned]

theorem exact (c : Channel f) :
    Adequate f s A ↔ ∀ t, Required s t → A t := by
  refine ⟨?_,sufficient c.chain⟩
  intro a t p
  apply Classical.byContradiction
  intro b
  apply ne p
  apply a (panel s t) (legal s t)
  · intro u m e
    exact ((fiber c p).mp e).resolve_right (fun z => b (z ▸ m))
  exact (fiber c p).mpr (.inr rfl)

#print axioms pinnedFlip
#print axioms pinnedSwap
#print axioms fiber
#print axioms exact
end HistoryBranchLocal
end Envelope
