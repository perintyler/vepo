import TightScale
namespace Counts
namespace Short
variable {α : Type} {x : α} {xs : List α} {ys : List Nat} {ps : System α}
  {p q : Rule α} {y d k : Nat}

abbrev Bid := Nat × Nat

def trials (x : α) (xs : List α) (ys : List Nat) (ps : System α) : List Bid :=
  let ups := ps.filter (fun p => 0 < p.coeff x)
  let amount (p : Rule α) := (deficit xs ys p).toNat
  (1,0) :: (ups.map (fun p => (1,amount p / (p.coeff x).toNat)) ++
    ups.map (fun p => ((p.coeff x).toNat,amount p)))

theorem choice (t : Solves xs ys (project x ps)) :
    ∃ b ∈ trials x xs ys ps, 0 < b.1 ∧ Lifts x xs ys ps b.1 b.2 := by
  by_cases e : largest x xs ys ps = 0
  · refine ⟨(1,0),by simp [trials],by decide,shrink t ?_⟩
    simp [e]
  obtain ⟨p,m,h,a,r⟩ := tight e
  refine ⟨((p.coeff x).toNat,(deficit xs ys p).toNat),?_,by simp [h],shrink t ?_⟩
  · exact List.mem_cons_of_mem _ (List.mem_append_right _ (List.mem_map.mpr
      ⟨p,List.mem_filter.mpr ⟨m,decide_eq_true h⟩,rfl⟩))
  simpa only [Int.toNat_of_nonneg a,Int.toNat_of_nonneg (show 0 ≤ p.coeff x by omega)] using r

def check (x : α) (xs : List α) (ys : List Nat) (ps : System α) (b : Bid) :=
  ps.all fun p => decide ((b.1 : Int)*deficit xs ys p ≤ p.coeff x * b.2)

def select (x : α) (xs : List α) (ys : List Nat) (ps : System α) :=
  (trials x xs ys ps).find? (check x xs ys ps)

theorem selected (t : Solves xs ys (project x ps)) :
    ∃ b, select x xs ys ps = some b := by
  obtain ⟨b,m,_,h⟩ := choice t
  cases e : select x xs ys ps with
  | some b => exact ⟨_,rfl⟩
  | none =>
    have no := List.find?_eq_none.mp e b m
    simp [check] at no
    obtain ⟨p,r,s⟩ := no
    exact False.elim (Int.not_lt_of_ge (h p r) s)

theorem chosen {b : Bid} (e : select x xs ys ps = some b) :
    Lifts x xs ys ps b.1 b.2 := by
  have t := List.find?_some e
  simpa [check,Lifts] using t

#print axioms selected
end Short
end Counts
