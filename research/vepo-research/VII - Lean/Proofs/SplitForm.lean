import SplitDemand
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

theorem perm (l : ∀ i∈w, i=x ∨ i=y) (t : x≠y) :
    (List.replicate (w.count x) x ++ List.replicate (w.count y) y).Perm w := by
  apply List.perm_iff_count.mpr
  intro i
  rw [List.count_append,List.count_replicate,List.count_replicate]
  by_cases a : x=i
  · subst i;simp [Ne.symm t]
  by_cases b : y=i
  · subst i;simp [t]
  have z : i∉w := by intro p;rcases l _ p with rfl|rfl <;> contradiction
  simp [a,b,List.count_eq_zero_of_not_mem z]

theorem form (m : Mixed w) (l : width w≤2) :
    ∃ x y a b, x≠y ∧ 0<a ∧ a≤b ∧ a+b=w.length ∧
      (List.replicate a x ++ List.replicate b y).Perm w := by
  obtain ⟨x,p,y,q,e⟩ := m
  have u : ∀ i∈w, i=x ∨ i=y := by
    intro i t
    by_cases r : i=x
    · exact .inl r
    by_cases s : i=y
    · exact .inr s
    have j : [i,x,y].Nodup := by simp [r,s,e]
    have z : [i,x,y]⊆w.eraseDups := by
      intro k v
      simp at v
      rcases v with rfl|rfl|rfl <;> simp [p,q,t]
    have h : 3≤width w := j.length_le_of_subset z
    omega
  by_cases d : w.count x≤w.count y
  · have f := perm u e
    exact ⟨x,y,_,_,e,List.count_pos_iff.mpr p,d,by simpa using f.length_eq,f⟩
  have f := perm (fun i t => (u i t).symm) (Ne.symm e)
  exact ⟨y,x,_,_,Ne.symm e,List.count_pos_iff.mpr q,by omega,by simpa using f.length_eq,f⟩

#print axioms perm
#print axioms form
end HistorySplit
end Envelope
