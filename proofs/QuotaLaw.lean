import ReverseOrder
namespace Obstructions
namespace Quota

variable {n k : Nat} {s : Mask}

open Classical in
noncomputable def block (pos : 0 < n) (k : Nat) (s : Mask) (i : Nat) : Task n k :=
  if t : size s i < n then
    (⟨size s i,t⟩,if s i then ⟨min i k,by omega⟩ else ⟨k,by omega⟩)
  else (⟨n-1,by omega⟩,⟨0,by omega⟩)

theorem obstruction (pos : 0 < n) (b : size s k ≤ n) :
    Chain before k (block pos k s) ∧
    ∀ i, i < k → s i → (block pos k s i).2.val = i := by
  constructor
  · intro i j l h
    by_cases eq : i=j
    · subst j
      exact ordered.1 _
    have top := growing (s:=s) (Nat.le_of_lt h)
    have g := growing (s:=s) l
    have v : s i → size s i < size s j := increase (by omega)
    by_cases m : s i
    · have := v m
      simp only [before,block,m,↓reduceIte]
      repeat' split
      all_goals simp only [Fin.lt_def,Fin.le_def,Fin.ext_iff] <;> first | omega | exact .inr ⟨trivial,Nat.le_refl _⟩
    · simp only [before,block,m,↓reduceIte]
      repeat' split
      all_goals simp only [Fin.lt_def,Fin.le_def,Fin.ext_iff] <;> first | omega | exact .inr ⟨trivial,Nat.le_refl _⟩
  · intro i l m
    have g := increase l m
    simp [block,show size s i < n by omega,m,Nat.min_eq_left (by omega : i ≤ k)]

abbrev Instance (n k : Nat) : Task n k → Nat → Prop := accepts

theorem quota (pos : 0 < n) (e : Mask) :
    (∃ t, Plan before (erase (Instance n k) e) k t) ↔ n < size (rest e) k := by
  constructor
  · intro h
    apply Nat.lt_of_not_ge
    intro b
    obtain ⟨c,z⟩ := obstruction pos b
    exact (dual ordered).mpr ⟨_,c,fun i l p => p.1 (z i l p.2)⟩ h
  · intro h
    apply Classical.byContradiction
    intro no
    obtain ⟨x,c,a⟩ := (dual ordered).mp no
    have b := atMost (s:=rest e) c (fun i l m =>
      Classical.byContradiction (fun ne => a i l ⟨ne,m⟩))
    omega

theorem threshold (pos : 0 < n) (e : Mask) :
    (∃ t, Plan before (erase (Instance n (2*n+1)) e) (2*n+1) t) ↔
      size e (2*n+1) ≤ n := by
  rw [quota pos]
  have := sum e (2*n+1)
  omega

def used {Q : Type} (t : Q → Nat) : Mask := fun i => ∃ q, t q=i

theorem intersect (pos : 0 < n) {t u : Task n (2*n+1) → Nat}
    (p : Plan before accepts (2*n+1) t) (r : Plan before accepts (2*n+1) u) :
    ∃ a b, t a = u b := by
  apply Classical.byContradiction
  intro no
  have l := (threshold pos (rest (used t))).mp
    ⟨t,p.1,fun q => ⟨(p.2 q).1,(p.2 q).2,fun m => m ⟨q,rfl⟩⟩⟩
  have g := (threshold pos (used t)).mp
    ⟨u,r.1,fun q => ⟨(r.2 q).1,(r.2 q).2,fun ⟨a,e⟩ => no ⟨a,q,e⟩⟩⟩
  have := sum (used t) (2*n+1)
  omega

#print axioms quota
#print axioms threshold
#print axioms intersect
end Quota
end Obstructions
