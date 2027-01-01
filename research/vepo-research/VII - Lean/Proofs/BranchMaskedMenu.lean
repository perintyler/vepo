import BranchMaskedPair
namespace Envelope
namespace HistoryBranchMask
open HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open HistoryGroupPanel

def cube (n : Nat) : List (Pattern n) :=
  (List.range (2^n)).map fun m i => m.testBit i.val

theorem listed (s : Pattern n) : s∈cube n :=
  List.mem_map.mpr ⟨pack s,List.mem_range.mpr (fitsBits s),funext (HistoryGroupPanel.recover s)⟩

def Exposes (s t u v : Pattern n) (w : Word) :=
  Over (HistoryBranchClass.allowed n) w ∧ answer s w=answer t w ∧
    HistoryBranchRaw.raw u w≠HistoryBranchRaw.raw v w

open Classical in
noncomputable def choice (s t u v : Pattern n) : List Word :=
  if h : ∃ w, Exposes s t u v w then [h.choose] else []

noncomputable def menu (s t : Pattern n) :=
  (cube n).flatMap fun u => (cube n).flatMap fun v => choice s t u v

theorem safe (m : w∈menu s t) :
    Over (HistoryBranchClass.allowed n) w ∧ answer s w=answer t w := by
  obtain ⟨u,_,p⟩ := List.mem_flatMap.mp m
  obtain ⟨v,_,b⟩ := List.mem_flatMap.mp p
  simp only [choice] at b
  split at b
  · next h =>
    obtain rfl := List.mem_singleton.mp b
    exact ⟨h.choose_spec.1,h.choose_spec.2.1⟩
  cases b

theorem trapped (c : Channel f) (e : EqualOn f u v (menu s t)) : Trapped s t u v := by
  intro w o a
  apply Classical.byContradiction
  intro z
  have p : ∃ x, Exposes s t u v x := ⟨w,o,a,z⟩
  have m : p.choose∈menu s t := by
    apply List.mem_flatMap.mpr
    refine ⟨u,listed u,List.mem_flatMap.mpr ⟨v,listed v,?_⟩⟩
    simp [choice,p]
  exact p.choose_spec.2.2 (c.strong _ _ _ (e _ m))

theorem law (c : Channel f) (a : Required s t) (b : Above s t) :
    EqualOn f u v (menu s t) ↔ u=v ∨ (u=s ∧ v=t) ∨ (u=t ∧ v=s) := by
  constructor
  · intro e
    by_cases d : u=v
    · exact .inl d
    exact .inr (forced (trapped c e) d a b)
  rintro (rfl|⟨rfl,rfl⟩|⟨rfl,rfl⟩) w m
  · rfl
  · exact c.weak _ _ _ (safe m).2
  exact c.weak _ _ _ (safe m).2.symm

#print axioms listed
#print axioms safe
#print axioms trapped
#print axioms law
end HistoryBranchMask
end Envelope
