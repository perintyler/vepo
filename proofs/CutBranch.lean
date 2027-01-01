import CutMinimum
namespace CutModel

def witness : Option (Bits × Net) → Bits
  | none => Flow.probe
  | some (s,g) => flipBits s (Flow.solve g.arcs).x

theorem solved {fs : List File} (a : prepare fs≠none) :
    Best (price fs) (witness (prepare fs)) := by
  cases e : prepare fs with
  | none => contradiction
  | some c =>
    rcases c with ⟨s,g⟩
    apply (decode e (Flow.solve g.arcs).h).mpr
    exact fun z t => ((Flow.optimum g).2 z t).2

def branch (fs : List File) (D : SetList) (v : Bits) :=
  force D v (witness (prepare (restrict fs D v)))

theorem branchLaw {fs : List File} {D : SetList} {v x : Bits}
    (a : Balanced (delete (signs fs) D)) (p : Pinned D v x) :
    price fs (branch fs D v) ≤ price fs x := by
  have h : prepare (restrict fs D v)≠none := by
    rw [ne_eq,reject,restrictLaw,pinLaw]
    exact fun z => z a
  have u := solved h x
  have t : force D v x=x := by
    funext i
    unfold force
    split
    · exact (p i (by assumption)).symm
    rfl
  rw [restrictLaw] at u
  unfold residual at u
  rw [t] at u
  exact u

def choose (f : Energy) : List Bits → Option Bits
  | [] => none
  | x::xs =>
    match choose f xs with
    | none => some x
    | some y => if f x≤f y then some x else some y

theorem noChoice (f : Energy) (xs : List Bits) : choose f xs=none ↔ xs=[] := by
  cases xs with
  | nil => simp [choose]
  | cons x xs => rw [choose];split <;> simp_all <;> split <;> simp

theorem least {f : Energy} {xs : List Bits} {y : Bits} (a : choose f xs=some y) :
    ∀ x∈xs, f y≤f x := by
  induction xs generalizing y with
  | nil => simp
  | cons z xs ih =>
    rw [choose] at a
    split at a
    · rename_i e
      have := (noChoice f xs).mp e
      subst xs
      cases a
      simp
    rename_i u e
    intro x m
    split at a
    · cases a
      rcases List.mem_cons.mp m with rfl|h
      · omega
      have := ih e x h
      omega
    cases a
    rcases List.mem_cons.mp m with rfl|h
    · omega
    exact ih e _ h

#print axioms branchLaw
end CutModel
