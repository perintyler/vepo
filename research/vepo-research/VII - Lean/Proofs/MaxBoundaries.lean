import JointAncestors
namespace Envelope
namespace MaxKey
open Arms Copies
variable {H : Row} {I : Nat → Prop} {x : Nat}

theorem zeroInputs (a : Covers H I []) : Safe H I [] := by
  intro w t b
  have no : w=[] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro x m
    have := (a w t x m).2.1
    simp at this
  rw [no]

theorem singleton (a : UnitRows I H) (h : I x) : ¬ Safe H I [x] := by
  have f : Free H [x] := by simp [Free]
  have y : Class H I [x] ([x]++[x]) :=
    ⟨by simp [Over,h],(sameMax H (show [x] ⊆ [x] from fun _ m => m)).trans (fixedMax f)⟩
  have s : Sum H ([x]++[x]) x 0 := repeated a h 2
  obtain ⟨c,n,p⟩ := attain s
  intro t
  have := ((t _ y c).mpr ⟨by simp,n,p⟩).1
  simp at this

def island : Row := fun x c n =>
  (x=c ∧ n=0) ∨ (x<2 ∧ c=2 ∧ n=1) ∨
  (x=3 ∧ c=4 ∧ n=1) ∨ (x=4 ∧ c=3 ∧ n=1)

def lit (x : Nat) := x=0 ∨ x=1 ∨ x=3 ∨ x=4

theorem islandReach (x y : Nat) : Reach island x y ↔
    x=y ∨ x<2 ∧ y=2 ∨ x=3 ∧ y=4 ∨ x=4 ∧ y=3 := by
  simp [Reach,island,exists_or]

theorem islandTrans (i j k : Nat) (a : Reach island i j) (b : Reach island j k) :
    Reach island i k := by
  rw [islandReach] at *
  omega

theorem islandUnit : UnitRows lit island := by
  refine ⟨fun _ _ => .inl ⟨rfl,rfl⟩,?_⟩
  simp [island]

theorem islandMax : Class island lit [0,1] [0,1,3,4] := by
  classical
  refine ⟨by simp [Over,lit],?_⟩
  unfold maxima
  rw [Leaves.noDup (by decide : ([0,1,3,4] : Word).Nodup)]
  simp [islandReach]

theorem islandWin {v : Word} (a : v ⊆ [0,1]) : Picks island ([0,1]++v) 2 := by
  have only (c : Nat) : Common island [0,1] c ↔ c=2 := by
    simp [Common,islandReach]
    omega
  rw [pick (by simp)]
  refine ⟨(eligible a).mpr ((only _).mpr rfl),fun c t => ?_⟩
  have eq := (only c).mp ((eligible a).mp t)
  subst c
  exact .inr ⟨rfl,Nat.le_refl _⟩

theorem cycleBreak :
    Picks island [0,1] 2 ∧ Break island lit [0,1] 2 2 ∧
    ∀ x, Admits island lit [0,1] x → ∀ k,
      Picks island ([0,1]++List.replicate k x) 2 := by
  refine ⟨islandWin (v:=[]) (by simp),⟨_,islandMax,by decide,?_⟩,?_⟩
  · intro p
    have := ((pick p.1).mp p).1 3 (by simp)
    simp [islandReach] at this
  rintro x ⟨h,m,_⟩ k
  simp [lit] at h
  simp [islandReach] at m
  have t : x ∈ ([0,1] : Word) := by simp;omega
  exact islandWin (repeats t)

#print axioms singleton
#print axioms cycleBreak
end MaxKey
end Envelope
