import MaximalKey
namespace Envelope
namespace MaxKey
open Arms Copies
variable {H : Row} {I : Nat → Prop} {u w v : Word} {b x c : Nat}

def Possible (H : Row) (I : Nat → Prop) (u : Word) (x : Nat) :=
  ∃ w, Class H I u w ∧ x ∈ w

def Along (H : Row) (I : Nat → Prop) (u : Word) (x c : Nat) :=
  ∃ w, Class H I u w ∧ x ∈ w ∧ Common H w c

def Consistent (H : Row) (I : Nat → Prop) (u : Word) (b : Nat) :=
  ∀ x, Possible H I u x → Reach H x b ∧
    ∀ c, Along H I u x c → dist H x b ≤ dist H x c

theorem exactKey (p : Picks H u b) : Safe H I u ↔ Consistent H I u b := by
  rw [winner p]
  constructor
  · intro all x a
    obtain ⟨w,y,h⟩ := a
    have q := all w y
    refine ⟨((pick q.1).mp q).1 x h,?_⟩
    rintro c ⟨v,t,m,g⟩
    apply (stable (all v t)).mp _ c g x m
    intro z s
    refine all (v++z) ⟨?_,(sameMax H s).trans t.2⟩
    intro i j
    exact t.1 i ((List.mem_append.mp j).elim id (fun r => s r))
  intro localCheck w y
  obtain ⟨v,t⟩ := (members y).exists_perm_append
  apply (permPick t).mpr
  apply Classical.byContradiction
  intro no
  have inW : v ⊆ w := fun _ a => t.mem_iff.mpr (List.mem_append_right _ a)
  rcases (loses p).mp no with ⟨x,m,h⟩|⟨c,a,g,z⟩
  · exact h (localCheck x ⟨w,y,inW m⟩).1
  have all : Common H w c := fun _ m => join.mpr ⟨a,g⟩ _ (t.mem_iff.mp m)
  have lim : ∀ x ∈ v, gain H b c x ≤ 0 := by
    intro x m
    have := (localCheck x ⟨w,y,inW m⟩).2 c ⟨w,y,inW m,all⟩
    unfold gain
    omega
  have bound := aggregate (fun _ m => m) lim
  rw [Nat.mul_zero] at bound
  have := positive p a
  omega

theorem noBack (y : Class H I u w) (m : x ∈ w) :
    ∀ z ∈ u, x ≠ z → ¬ Reach H x z := by
  classical
  intro z a
  rw [← y.2] at a
  exact of_decide_eq_true (List.mem_filter.mp a).2 x m

theorem incoming (a : Class H I u w) (m : x ∈ w) (out : x ∉ u) :
    ∃ z ∈ w, Above H z x := by
  classical
  apply Classical.byContradiction
  intro no
  apply out
  rw [← a.2]
  exact List.mem_filter.mpr ⟨List.mem_eraseDups.mpr m,decide_eq_true
    (fun z g ne h => no ⟨z,g,ne,h⟩)⟩

theorem rebuild (a : Class H I u w) (sub : v ⊆ w)
    (kept : ∀ z ∈ v, z ∉ u → ∃ x ∈ v, Above H x z) :
    Class H I u (u++v) := by
  classical
  have fr := freeMax H w
  rw [a.2] at fr
  have small : u++v ⊆ w := List.append_subset.mpr ⟨(members a).subset,sub⟩
  refine ⟨fun _ m => a.1 _ (small m),?_⟩
  let keep := fun y => decide (∀ x ∈ u++v, x ≠ y → ¬ Reach H x y)
  have yes : ∀ y ∈ u, keep y = true := fun y m =>
    decide_eq_true (fun _ h => noBack a (small h) y m)
  have no : ∀ y ∈ (v.removeAll u).eraseDups, ¬ keep y = true := by
    intro y h t
    have m : y ∈ (u++v).eraseDups := by
      rw [List.eraseDups_append]
      exact List.mem_append_right _ h
    have nd := distinct (u++v)
    rw [List.eraseDups_append,List.nodup_append] at nd
    have out : y ∉ u := fun z => nd.2.2 y (List.mem_eraseDups.mpr z) y h rfl
    have inV := (List.mem_append.mp (List.mem_eraseDups.mp m)).resolve_left out
    obtain ⟨z,g,ne,r⟩ := kept y inV out
    exact of_decide_eq_true t z (List.mem_append_right _ g) ne r
  change ((u++v).eraseDups.filter keep) = u
  rw [List.eraseDups_append,Leaves.noDup fr.1,List.filter_append,
    List.filter_eq_self.mpr yes,List.filter_eq_nil_iff.mpr no,List.append_nil]

theorem localAlong (t : ∀ i j k, I i → I j → Reach H i j → Reach H j k → Reach H i k)
    (y : Possible H I u x) :
    Along H I u x c ↔ Common H u c ∧ Reach H x c := by
  classical
  constructor
  · rintro ⟨w,a,m,h⟩
    exact ⟨fun _ g => h _ ((members a).subset g),h _ m⟩
  rintro ⟨g,r⟩
  obtain ⟨w,a,m⟩ := y
  let v := w.filter fun z => decide (Reach H z c)
  have ok : Common H v c := fun _ l => of_decide_eq_true (List.mem_filter.mp l).2
  refine ⟨_,rebuild a (v:=v) List.filter_sublist.subset ?_,
    List.mem_append_right _ (List.mem_filter.mpr ⟨m,decide_eq_true r⟩),join.mpr ⟨g,ok⟩⟩
  intro z l out
  have h := (List.mem_filter.mp l).1
  obtain ⟨i,k,q⟩ := incoming a h out
  exact ⟨i,List.mem_filter.mpr ⟨k,decide_eq_true (t i z c (a.1 _ k) (a.1 _ h) q.2 (ok _ l))⟩,q⟩

#print axioms exactKey
#print axioms localAlong
end MaxKey
end Envelope
