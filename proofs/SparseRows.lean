import CountDeterminant
namespace Exterior
namespace Packing
open Pivot
variable {α : Type} {xs : List α} {ys : List Nat} {ps : Counts.System α}
  {v : Vec} {n d i k : Nat} {rs : List Vec}

theorem independent (h : blade n rs ≠ zero) : rs.Nodup := by
  induction rs with
  | nil => simp
  | cons r rs ih =>
    refine List.nodup_cons.mpr ⟨fun t => h (duplicate t n),ih ?_⟩
    intro e
    apply h
    rw [blade,e,wedgeZero]

theorem extract (p : 0<v 0) (t : rs ⊆ rows xs ps) (g : Perp (xs.length+1) v rs)
    (e : det (xs.length+1) (unit 0::rs) ≠ 0) (l : rs.length=xs.length)
    (a : ps.length < xs.length) :
    ∃ i, i<xs.length ∧ tail v i=0 := by
  have d : (unit 0::rs).Nodup := independent (n:=xs.length+1) (by
    intro z
    apply e
    rw [det,z];rfl)
  have m : ¬ rs ⊆ ps.map (coeff xs) := by
    intro b
    have := (List.nodup_cons.mp d).2.length_le_of_subset b
    rw [List.length_map] at this
    omega
  apply Classical.byContradiction
  intro no
  apply m
  intro r h
  rcases List.mem_append.mp (t h) with y|y
  · obtain ⟨j,k,rfl⟩ := List.mem_map.mp y
    have b := List.mem_range.mp k
    have f := g _ h
    rw [eval _ b] at f
    cases j with
    | zero => omega
    | succ i => exact False.elim (no ⟨i,by omega,f⟩)
  exact y

theorem removed (a : i<xs.length) (h : v i=0) :
    ∃ xs' : List α, xs'.Sublist xs ∧ xs'.length+1=xs.length ∧
      ∃ ys, ∀ f : α → Int, Counts.dot f xs' ys = Counts.dot f xs (read xs.length v) := by
  induction xs generalizing i v with
  | nil => contradiction
  | cons x xs ih =>
    cases i with
    | zero =>
      refine ⟨xs,(List.Sublist.refl _).cons _,rfl,read xs.length (tail v),fun f => ?_⟩
      simp [read,Counts.dot,h]
    | succ i =>
      obtain ⟨us,t,l,ys,e⟩ := ih (v:=tail v) (Nat.lt_of_succ_lt_succ a) h
      refine ⟨x::us,t.cons_cons x,by simp [l],(v 0).toNat::ys,fun f => ?_⟩
      rw [List.length_cons,read,Counts.dot,Counts.dot,e]

theorem shrink (h : Counts.Solves xs ys ps) (a : ps.length < xs.length) :
    ∃ xs' : List α, xs'.Sublist xs ∧ xs'.length+1=xs.length ∧ ∃ zs, Counts.Solves xs' zs ps := by
  obtain ⟨u,rs,F,P,T,G,E,L⟩ := vertex covers (initial h) (by change (0:Int)<1;omega)
  obtain ⟨i,b,z⟩ := extract P T G E L a
  obtain ⟨us,y,l,zs,v⟩ := removed b z
  refine ⟨us,y,l,zs,fun p m => ?_⟩
  have w (i) (r : i<xs.length) : 0 ≤ tail u i := by
    have f := F _ (covers (i+1) (by omega))
    rw [eval _ (by omega)] at f
    exact f
  have e := F _ (List.mem_append_right _ (List.mem_map.mpr ⟨p,m,rfl⟩))
  change 0 ≤ u 0*(-(p.demand:Int)) + dot xs.length (tail u) (columns p.coeff xs) at e
  have t := Int.mul_le_mul_of_nonneg_right (show 1 ≤ u 0 by omega) (Int.natCast_nonneg p.demand)
  rw [Int.one_mul] at t
  rw [Int.mul_neg] at e
  rw [Counts.Holds,v,recover _ w]
  omega

theorem reduce {xs : List α} {ys : List Nat} (h : Counts.Solves xs ys ps) :
    ∃ us : List α, us.Sublist xs ∧ us.length ≤ ps.length ∧ ∃ zs, Counts.Solves us zs ps := by
  by_cases b : xs.length ≤ ps.length
  · exact ⟨xs,.refl _,b,ys,h⟩
  obtain ⟨us,t,l,zs,v⟩ := shrink h (by omega)
  obtain ⟨ws,e,f,g⟩ := reduce v
  exact ⟨ws,e.trans t,f,g⟩
termination_by xs.length
decreasing_by omega

#print axioms reduce
end Packing
end Exterior
