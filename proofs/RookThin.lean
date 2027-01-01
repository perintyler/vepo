import RookProduct
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

def thin (M n : Nat) (bs : List Probe) :=
  ∀ j<n, (pay n M (flip bs)).count j=1

theorem unique (h : grid M n bs) (t : thin M n bs) (x : i<M)
    (y : j<n) (w : l<n) (a : (i,j)∈bs) (b : (i,l)∈bs) : j=l := by
  have f (u) (r : u<n) (s : (i,u)∈bs) : localTo (flip bs) u i := by
    obtain ⟨k,_,e,_⟩ := leaf r (t u r)
    have z : i=k := e (u,i) (List.mem_map.mpr ⟨_,s,rfl⟩) rfl
    exact z.symm ▸ e
  exact single (transposed h) y x w (f _ y a) (f _ w b)

theorem pureRow (q : 0<n) (h : grid M n bs) (t : thin M n bs)
    (v : i<M) (z : (pay M n bs).count i=0) (x : k<M) (d : k≠i) :
    ∃ p∈bs, n≤p.2 ∧ p.1=k := by
  apply Classical.byContradiction
  intro e
  have f (p : Probe) (m : p∈bs) (r : p.1=k) : p.2<n :=
    Nat.lt_of_not_ge fun w => e ⟨p,m,w,r⟩
  by_cases a : ∃ p∈bs, p.1=k
  · obtain ⟨⟨s,j⟩,m,r⟩ := a
    change s=k at r
    subst s
    have y := f _ m rfl
    apply d (single h x y v _ (untested v z _))
    rintro ⟨u,l⟩ b g
    change u=k at g
    subst u
    exact unique h t x (f _ b rfl) y b m
  exact d (single h x q v (fun p m r => False.elim (a ⟨p,m,r⟩)) (untested v z _))

theorem allLight (q : 0<n) (h : grid M n bs) (t : thin M n bs)
    (a : ¬active M n bs) : M-1+n≤bs.length := by
  obtain ⟨i,x,z⟩ := blank a
  let P (p : Probe) := decide (n≤p.2)
  have u : (List.range M).erase i ⊆ (bs.filter P).map Prod.fst := by
    intro k m
    obtain ⟨p,b,r,d⟩ := pureRow q h t x z (List.mem_range.mp (List.erase_subset m))
      (by rintro rfl;exact List.nodup_range.not_mem_erase m)
    exact List.mem_map.mpr ⟨_,List.mem_filter.mpr ⟨b,decide_eq_true r⟩,d⟩
  have v : List.range n ⊆ (bs.filter fun p => !P p).map Prod.snd := by
    intro j m
    have y := List.mem_range.mp m
    obtain ⟨k,_,_,b⟩ := leaf y (t j y)
    obtain ⟨⟨u,l⟩,g,r⟩ := List.mem_map.mp b
    have e : l=j := congrArg Prod.fst r
    exact List.mem_map.mpr ⟨_,List.mem_filter.mpr ⟨g,by simp [P,e,y]⟩,e⟩
  have c := (List.nodup_range.erase _).length_le_of_subset u
  have d := List.nodup_range.length_le_of_subset v
  have b := (List.filter_append_perm P bs).length_eq
  rw [List.length_erase_of_mem (List.mem_range.mpr x),List.length_range,List.length_map] at c
  rw [List.length_range,List.length_map] at d
  rw [List.length_append] at b
  omega

#print axioms allLight
end Rook
