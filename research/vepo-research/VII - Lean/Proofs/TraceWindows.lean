import SparePlans
import FailedSlots
namespace Windows
open Resident Obstructions

variable {I V C O : Type} {legal : Trace.Input I V → Prop} {x : Trace.Input I V}
  {m : Trace.Observer I V C O}

def Meets (p : Bag I → Prop) := ∀ a b, p a → p b → p (fun r => a r ∧ b r)

theorem finiteReduction (h : Meets (Trace.Cert legal x m)) (l : List I) :
    ∃ s, Trace.Cert legal x m s ∧ ∀ j, j ∈ l → s j → Trace.Local legal x m j := by
  induction l with
  | nil =>
    exact ⟨fun _ => True,fun _ _ t => Trace.replay (fun i _ => t i trivial),by simp⟩
  | cons i l ih =>
    obtain ⟨s,a,b⟩ := ih
    by_cases c : Trace.Local legal x m i
    · refine ⟨s,a,?_⟩
      intro j u v
      rcases List.mem_cons.mp u with rfl|t
      · exact c
      exact b j t v
    have ex : ∃ t, Trace.Cert legal x m t ∧ ¬ t i := by
      apply Classical.byContradiction
      intro no
      exact c (Trace.forced.mpr (fun t e => Classical.byContradiction (fun p => no ⟨t,e,p⟩)))
    obtain ⟨t,g,d⟩ := ex
    refine ⟨_,h s t a g,?_⟩
    rintro j u ⟨v,w⟩
    rcases List.mem_cons.mp u with rfl|z
    · contradiction
    exact b j z v

theorem meetLaw :
    Meets (Trace.Cert legal x m) ↔ ∃ s, Trace.Least legal x m s := by
  constructor
  · intro h
    obtain ⟨s,a,b⟩ := finiteReduction h (Trace.reads x m)
    have c : Trace.Cert legal x m (fun i => i ∈ Trace.reads x m) :=
      fun _ _ e => Trace.replay e
    apply Trace.leastIff.mpr
    exact fun y l e => h _ _ a c y l (fun i u => e i (b i u.2 u.1))
  · rintro ⟨s,h,d⟩ a b u v y l e
    exact h y l (fun i m => e i ⟨d a u i m,d b v i m⟩)

def valley (a b : Bag I) (i : Nat) : Bag I := fun r =>
  (i≤1 → a r) ∧ (1≤i → b r)

theorem convexValley (a b : Bag I) : Convex 3 (valley a b) := by
  intro i j l ij jl _ r x y
  exact ⟨fun u => x.1 (by omega),fun u => y.2 (by omega)⟩

theorem three (p : Bag I → Prop)
    (h : ∀ B, Convex 3 B → Interval 3 (fun i => p (B i))) : Meets p := by
  intro a b u v
  have left : valley a b 0 = a := by funext r; simp [valley]
  have right : valley a b 2 = b := by funext r; simp [valley]
  have mid : valley a b 1 = fun r => a r ∧ b r := by funext r; simp [valley]
  rw [← mid]
  exact h _ (convexValley a b) 0 1 2 (by decide) (by decide) (by decide)
    (by simpa only [left] using u) (by simpa only [right] using v)

theorem continuous {k : Nat} {B : Nat → Bag I} (c : Convex k B)
    (l : ∃ s, Trace.Least legal x m s) :
    Interval k (fun i => Trace.Cert legal x m (B i)) := by
  obtain ⟨s,h,f⟩ := l
  intro a i b u v t p q y g e
  exact h y g (fun r z => e r (c a i b u v t r (f _ p r z) (f _ q r z)))

theorem threeLaw :
    (∀ B, Convex 3 B → Interval 3 (fun i => Trace.Cert legal x m (B i))) ↔
    ∃ s, Trace.Least legal x m s :=
  ⟨fun h => meetLaw.mp (three _ h),fun h _ c => continuous c h⟩

#print axioms meetLaw
#print axioms threeLaw
end Windows
