import MoveFace
namespace Exterior
namespace Packing
open Pivot
variable {α : Type} {xs : List α} {ps : Counts.System α} {ys : List Nat}
  {rs us : List Vec} {x v r : Vec} {n i : Nat}

theorem fullList (h : rs.Nodup) (a : rs ⊆ us) (l : us.length ≤ rs.length) :
    us ⊆ rs := by
  intro z e
  apply Classical.byContradiction
  intro b
  have t := (List.nodup_cons.mpr ⟨b,h⟩).length_le_of_subset (List.cons_subset.mpr ⟨e,a⟩)
  rw [List.length_cons] at t
  omega

theorem free (l : 0<n) (a : 2 ≤ rs.length)
    (e : det n (unit 0::rs) ≠ 0) (m : x ∈ rs) :
    ∃ v : Vec, v 0=0 ∧ dot n v x=0 ∧ Feasible n rs v ∧ ∃ y, 0<dot n v y := by
  have pick {r : Vec} {us : List Vec} (m : x ∈ us)
      (h : det n (unit 0::r::us) ≠ 0) (s : rs ⊆ r::us) :
      ∃ v : Vec, v 0=0 ∧ dot n v x=0 ∧ Feasible n rs v ∧ ∃ y, 0<dot n v y := by
    obtain ⟨v,b,t,g⟩ := orientRow h l
    refine ⟨v,b,t _ m,fun z w => ?_,r,g⟩
    rcases List.mem_cons.mp (s w) with rfl|k
    · omega
    rw [t z k];omega
  cases rs with
  | nil => contradiction
  | cons r rs =>
    cases rs with
    | nil => simp at a
    | cons q rs =>
      rcases List.mem_cons.mp m with rfl|m
      · have g : det n (unit 0::q::x::rs) ≠ 0 := by
          have h := (front n q [unit 0,x] rs).mp e
          rw [switch]
          exact Int.neg_ne_zero.mpr h
        exact pick (by simp) g (by simp [List.subset_def];grind)
      exact pick m e (fun _ z => z)

theorem boundary (s : 1<xs.length) (a : ps.length+1 ≤ xs.length)
    (h : Counts.Solves xs ys (total :: ps)) :
    ∃ u : Vec, Feasible (xs.length+1) (rows xs (total::ps)) u ∧
      0<u 0 ∧ ∃ i, i<xs.length ∧ tail u i=0 := by
  obtain ⟨u,rs,F,P,T,G,E,L⟩ := vertex covers (initial h) (by change (0:Int)<1;omega)
  by_cases b : ∃ i, i<xs.length ∧ tail u i=0
  · exact ⟨u,F,P,b⟩
  have d : (unit 0::rs).Nodup := independent (n:=xs.length+1) (by
    intro z
    apply E
    rw [det,z];rfl)
  have q : rs ⊆ (total::ps).map (coeff xs) := by
    intro r t
    rcases List.mem_append.mp (T t) with y|y
    · obtain ⟨j,k,rfl⟩ := List.mem_map.mp y
      have g := List.mem_range.mp k
      have f := G _ t
      rw [eval _ g] at f
      cases j with
      | zero => omega
      | succ i => exact False.elim (b ⟨i,by omega,f⟩)
    exact y
  have e := fullList (List.nodup_cons.mp d).2 q (by simp [L,a])
  obtain ⟨v,z,f,k,r,w⟩ := free (by omega) (by omega) E (e (by simp : coeff xs total ∈ _))
  obtain ⟨j,m,l⟩ := down z f w
  have y : ∃ t ∈ rows xs (total::ps), dot (xs.length+1) v t < 0 :=
    ⟨unit j,covers j m,by rw [eval _ m];exact l⟩
  obtain ⟨t,tg,p,V,Z,H⟩ := step F P z y
  refine ⟨_,V,Z,?_⟩
  rcases List.mem_append.mp tg with t'|t'
  · obtain ⟨i,mi,rfl⟩ := List.mem_map.mp t'
    have g := List.mem_range.mp mi
    rw [eval _ g] at H
    cases i with
    | zero => omega
    | succ i => exact ⟨i,by omega,H⟩
  exact False.elim (Int.not_lt.mpr (k t (e t')) p)

#print axioms boundary
end Packing
end Exterior
