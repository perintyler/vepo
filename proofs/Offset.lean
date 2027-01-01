import Leaves
namespace Envelope
namespace Leaves
open Prune
variable {I : Nat → Prop} {H G : Row} {B K x c n : Nat} {E : Extension} {w : Word}

theorem noDup {xs : Word} (d : xs.Nodup) : xs.eraseDups = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp d
    rw [List.eraseDups_cons, List.filter_eq_self.mpr (by
      intro y e
      have : y ≠ x := fun h => a (h ▸ e)
      simp [this]),ih b]

theorem index {y} :
    y ∈ tips K w ↔ ∃ i, i < w.length ∧ y=K+i := by
  simp [tips,List.mem_range']

theorem disjoint (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w)
    (m : x ∈ tips K w) (p : Path (grow E K w) H x c n) (l : K ≤ c) : c=x := by
  obtain ⟨i,b,rfl⟩ := index.mp m
  rcases (tipPath r h o b).mp p with a|⟨_,t,_⟩
  · exact a.1
  · exact False.elim (Nat.not_lt_of_ge l (limit r h t))

theorem stable (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w) :
    maxima (Path (grow E K w) H) (tips K w) = tips K w := by
  classical
  unfold maxima
  rw [noDup (xs:=tips K w) (List.nodup_range' 1)]
  apply List.filter_eq_self.mpr
  intro y m
  apply decide_eq_true
  rintro x a ne ⟨n,t⟩
  obtain ⟨i,_,e⟩ := index.mp m
  exact ne (disjoint r h o a t (by omega)).symm

theorem offset {A R : Row} {v : Word}
    (eq : ∀ i (hi : i < v.length) m, A (K+i) c m ↔
      ∃ t, R v[i] c t ∧ m=t+1) :
    Sum A (tips K v) c n ↔ ∃ t, Sum R v c t ∧ n=t+v.length := by
  induction v generalizing n K with
  | nil => simp [Sum,tips]
  | cons a as ih =>
    have next : ∀ i (hi : i < as.length) m, A (K+1+i) c m ↔
        ∃ t, R as[i] c t ∧ m=t+1 := by
      intro i hi m
      rw [show K+1+i=K+(i+1) by omega]
      exact eq (i+1) (by simpa) m
    have first : ∀ m, A K c m ↔ ∃ t, R a c t ∧ m=t+1 := fun m => eq 0 (by simp) m
    change Sum A (K :: tips (K+1) as) c n ↔ _
    simp only [Sum,first,ih next,List.length_cons]
    constructor
    · rintro ⟨_,_,⟨j,p,e⟩,⟨k,q,g⟩,u⟩
      exact ⟨j+k,⟨j,k,p,q,rfl⟩,by omega⟩
    · rintro ⟨_,⟨j,k,p,q,e⟩,g⟩
      exact ⟨j+1,k+as.length,⟨j,p,rfl⟩,⟨k,q,rfl⟩,by omega⟩

theorem shifted (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w)
    (l : 2 ≤ w.length) :
    Sum (Path (grow E K w) H) (tips K w) c n ↔
      ∃ m, Sum (Path E H) w c m ∧ n=m+w.length := by
  by_cases a : c < K
  · apply offset
    intro i hi m
    rw [tipPath r h o hi]
    exact or_iff_right (by omega)
  cases w with
  | nil => simp at l
  | cons x xs =>
    cases xs with
    | nil => simp at l
    | cons y ys =>
      constructor
      · rintro ⟨_,_,s,⟨_,_,t,_⟩,_⟩
        have h₁ := disjoint r h o (x:=K) (index.mpr ⟨0,by simp,rfl⟩) s (by omega)
        have h₂ := disjoint r h o (x:=K+1) (index.mpr ⟨1,by simp,rfl⟩) t (by omega)
        omega
      · rintro ⟨_,⟨_,_,s,_⟩,_⟩
        exact False.elim (a (limit r h s))

theorem picks (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w) :
    Picks (Path (grow E K w) H) (tips K w) c ↔ Picks (Path E H) w c := by
  have len : (tips K w).length=w.length := by simp [tips]
  unfold Picks
  rw [len]
  apply and_congr_right
  intro l
  constructor
  · rintro ⟨n,s,t⟩
    obtain ⟨m,u,e⟩ := (shifted r h o l).mp s
    refine ⟨m,u,fun d k g => ?_⟩
    have := t d _ ((shifted r h o l).mpr ⟨k,g,rfl⟩)
    unfold Before at *
    omega
  · rintro ⟨n,s,t⟩
    refine ⟨n+w.length,(shifted r h o l).mpr ⟨n,s,rfl⟩,fun d k g => ?_⟩
    obtain ⟨m,u,e⟩ := (shifted r h o l).mp g
    have := t d m u
    unfold Before at *
    omega

#print axioms shifted
#print axioms stable
#print axioms picks
end Leaves
end Envelope
