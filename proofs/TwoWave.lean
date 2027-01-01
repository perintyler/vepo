import Waves
namespace Waves

theorem tiny {a : Nat} {xs : List Nat} (g : geom (a::xs))
    (small : ∀ i ∈ a::xs, i ≤ 2) :
    Allocation 1 (a::xs) xs.length 1 (a::xs).sum := by
  induction xs generalizing a with
  | nil =>
    have ha : a ≤ 1 := g.1
    exact .take (r:=1) (xs:=[]) (i:=0) (j:=1) (Nat.le_refl a) ha .skip
  | cons y ys ih =>
    have t := ih g.2 (fun i m => small i (by simp [m]))
    have z := Allocation.take (r:=1) (i:=1) (j:=0) (Nat.le_refl a) (small a (by simp)) t
    simpa [Nat.add_comm] using z

/-- Sorted block vectors, one block per sequential slot including zero
    padding. The hypothesis and conclusion are both combinatorial. -/
theorem twoWave (blocks : List Nat) (g : geom blocks) (o : sorted blocks)
    (size : 3 ≤ blocks.sum) :
    ∃ s, Possible blocks s ∧ 5*(blocks.sum+1) ≤ 7*s := by
  cases blocks with
  | nil => simp at size
  | cons a xs =>
    by_cases small : a ≤ 2
    · have all : ∀ i ∈ a::xs, i ≤ 2 := by
        intro i m
        rcases List.mem_cons.mp m with rfl|t
        · exact small
        exact Nat.le_trans ((List.pairwise_cons.mp o).1 i t) small
      exact ⟨_,⟨_,1,rfl,tiny g all⟩,by omega⟩
    cases xs with
    | nil =>
      have : a ≤ 1 := g.1
      omega
    | cons y ys =>
      obtain ⟨mid,last,z,rest,e,gt,le,hy,g'⟩ :=
        Waves.split (a:=a) g.2 (by omega) (by simpa using g.1)
      rw [e] at o ⊢
      exact schedules gt le hy g' o

/-- Spend all remaining slots on the first block, or split them.
    This recursion is also an executable upper bound on Allocation. -/
def opt (r : Nat) : List Nat → Nat → Nat → Nat
  | [], _, _ => 0
  | a::xs, e, l =>
    ((List.range (e+1)).flatMap fun i => (List.range (l+1)).map fun j =>
      min a (capacity r i j) + opt r xs (e-i) (l-j)).foldl max 0

theorem belowFold {n a : Nat} {xs : List Nat} (h : n ∈ xs ∨ n ≤ a) :
    n ≤ xs.foldl max a := by
  induction xs generalizing a with
  | nil => simpa using h
  | cons x xs ih =>
    rw [List.foldl_cons]
    apply ih
    simp only [List.mem_cons] at h
    rcases h with (rfl|m)|m
    · exact Or.inr (by omega)
    · exact Or.inl m
    · exact Or.inr (by omega)

theorem bound {r e l s : Nat} {xs : List Nat} (a : Allocation r xs e l s) :
    s ≤ opt r xs e l := by
  induction a with
  | skip => omega
  | @take x xs e l t i j k b c _ ih =>
    rw [opt]
    apply Nat.le_trans (m:=min x (capacity r i j) + opt r xs e l) (by omega)
    apply belowFold
    exact Or.inl (List.mem_flatMap.mpr ⟨i,List.mem_range.mpr (by omega),
      List.mem_map.mpr ⟨j,List.mem_range.mpr (by omega),by simp⟩⟩)

theorem equalityExample : (∃ s, Possible [3,2,1] s ∧ s=5) ∧
    ∀ s, Possible [3,2,1] s → s ≤ 5 := by
  have upper : ∀ s, Possible [3,2,1] s → s ≤ 5 := by
    rintro s ⟨e,r,h,a⟩
    apply Nat.le_trans (bound a)
    change e+r=3 at h
    have options : (e=0 ∧ r=3) ∨ (e=1 ∧ r=2) ∨ (e=2 ∧ r=1) ∨ (e=3 ∧ r=0) := by omega
    rcases options with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩ <;> decide
  obtain ⟨s,p,g⟩ := twoWave [3,2,1] (by simp [geom]) (by simp [sorted]) (by decide)
  have := upper _ p
  change 5*(6+1) ≤ 7*s at g
  exact ⟨⟨_,p,by omega⟩,upper⟩

#print axioms twoWave
#print axioms bound
#print axioms equalityExample
end Waves
