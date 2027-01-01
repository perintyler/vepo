import PivotRows
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}

/-- Except for the anchor, take only cheap sources. Force one of them three times. -/
theorem focus (m : x ∈ w) (e : y ≠ x) (h : y ∈ w) (f : dist H y i = 1)
    (b : w.eraseDups.length ≤ d) :
    ∃ v : Word, v ⊆ w ∧ 1 ≤ v.length ∧ (x::v).length ≤ 2*d ∧
      x ∉ v ∧ 3 ≤ v.count y ∧ (∀ z ∈ v, dist H z i=1) ∧
      ∀ z ∈ w, z≠x → dist H z i=1 → 2 ≤ v.count z := by
  let c := w.eraseDups.filter fun z => z ≠ x ∧ dist H z i = 1
  have p (z) : z ∈ c ↔ z ∈ w ∧ z≠x ∧ dist H z i=1 := by simp [c]
  have nodup : (x::c).Nodup := List.nodup_cons.mpr
    ⟨by simp [p],List.Nodup.sublist List.filter_sublist (Arms.distinct w)⟩
  have sub : x::c ⊆ w.eraseDups :=
    List.cons_subset.mpr ⟨List.mem_eraseDups.mpr m,List.filter_sublist.subset⟩
  have := Nat.le_trans (nodup.length_le_of_subset sub) b
  rw [List.length_cons] at this
  have u : 1 ≤ c.count y := List.count_pos_iff.mpr ((p y).mpr ⟨h,e,f⟩)
  refine ⟨y::(c++c),?_,by simp,?_,?_,?_,?_,?_⟩
  · intro z t
    simp only [List.mem_cons,List.mem_append,p] at t
    rcases t with rfl|t|t
    · exact h
    · exact t.1
    exact t.1
  · simp only [List.length_cons,List.length_append];omega
  · simp [p,Ne.symm e]
  · simp [List.count_append];omega
  · intro z t
    simp only [List.mem_cons,List.mem_append,p] at t
    grind
  intro z t a r
  have : 1 ≤ c.count z := List.count_pos_iff.mpr ((p z).mpr ⟨t,a,r⟩)
  rw [List.count_cons,List.count_append]
  split <;> omega

theorem anchorLoses (b : Two I G) (c : Common G w x)
    (l : 2 ≤ dist G y x) (bnd : dist H x i ≤ 2) (sub : v ⊆ w) (e : x ∉ v)
    (t : 3 ≤ v.count y) (r : ∀ z ∈ v, dist H z i=1) :
    cost H (x::v) i < cost G (x::v) x := by
  have p := penaltyAt (v:=v) (fun z u => positive b.unit (c _ (sub u))
    (fun f => e (f ▸ u))) l
  change dist H x i + cost H v i < dist G x x + cost G v x
  rw [atOne r];omega

#print axioms focus
#print axioms anchorLoses

end Shallow
end Envelope
