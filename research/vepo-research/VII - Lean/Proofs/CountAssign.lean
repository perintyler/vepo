import KCostUniform
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

variable {f g : Nat → Nat}

theorem assign (t : u.Nodup) (p : (u.map f).Perm (v.map g)) :
    ∃ h, (u.map h).Perm v ∧ ∀ i∈u, f i=g (h i) := by
  induction u generalizing v with
  | nil =>
    have e := p.length_eq.symm
    simp at e
    exact ⟨id,by simp [e],by simp⟩
  | cons x xs ih =>
    obtain ⟨z,t⟩ := List.nodup_cons.mp t
    obtain ⟨y,b,e⟩ := List.mem_map.mp (p.subset (List.mem_map_of_mem (by simp : x∈x::xs)))
    have q := p.trans ((List.perm_cons_erase b).map g)
    rw [List.map_cons,List.map_cons,e] at q
    obtain ⟨a,c,d⟩ := ih t q.cons_inv
    let h := fun i => if i=x then y else a i
    have r : xs.map h=xs.map a :=
      List.map_congr_left (by intro i l;simp [h,show i≠x by intro w;exact z (w ▸ l)])
    refine ⟨h,?_,?_⟩
    · rw [List.map_cons,r,show h x=y by simp [h]]
      exact (c.cons _).trans (List.perm_cons_erase b).symm
    intro i l
    rcases List.mem_cons.mp l with rfl|l
    · simp [h,e]
    simp [h,show i≠x by intro w;exact z (w ▸ l),d i l]

theorem countAt (q : ∀ j∈u, f j=f i → j=i) : (u.map f).count (f i)=u.count i := by
  induction u with
  | nil => simp
  | cons j xs ih =>
    rw [List.map_cons,List.count_cons,List.count_cons,ih (fun a b => q a (by simp [b]))]
    by_cases e : j=i
    · simp [e]
    have z : f j≠f i := fun a => e (q j (by simp) a)
    simp [e,z]

#print axioms assign
#print axioms countAt
end HistoryCounts
end Envelope
