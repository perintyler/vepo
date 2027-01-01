import IsoLaw
import RawCapLaw
import BinaryCapLaw
namespace Envelope
namespace HistoryKCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso

theorem fresh (p : x∉w) : width (x::w)=width w+1 := by
  have e : w.filter (fun y => !(y==x))=w := by
    apply List.filter_eq_self.mpr
    intro y q
    simp [show y≠x by intro h;exact p (h ▸ q)]
  simp [width,List.eraseDups_cons,e]

theorem repeats (p : width w<w.length) : ∃ x∈w, x∈w.erase x := by
  induction w with
  | nil => simp at p
  | cons x xs ih =>
    by_cases z : x∈xs
    · exact ⟨x,by simp,by simp [z]⟩
    rw [fresh z,List.length_cons] at p
    obtain ⟨i,b,t⟩ := ih (by omega)
    have q : x≠i := by intro r;exact z (r.symm ▸ b)
    exact ⟨i,by simp [b],by simp [q,t]⟩

theorem eraseWidth (t : x∈w.erase x) : width (w.erase x)=width w := by
  have e : ∀ i, i∈w.erase x ↔ i∈w := by
    intro i
    by_cases b : i=x
    · subst i;exact iff_of_true t (List.mem_of_mem_erase t)
    exact List.mem_erase_of_ne b
  apply List.Perm.length_eq
  exact (List.perm_ext_iff_of_nodup (Arms.distinct _) (Arms.distinct _)).mpr
    (by simp [e])

theorem splitOne (p : width w<w.length) (m : Mixed w) :
    ∃ u, width u=width w+1 ∧ u.length=w.length ∧ Matches u w := by
  obtain ⟨x,b,t⟩ := repeats p
  let y := center w
  let f := fun z => if z=y then x else z
  have c : y∉w.erase x := fun a => Nat.lt_irrefl _ (middle (List.mem_of_mem_erase a))
  have e : (w.erase x).map f=w.erase x := by
    have h : ∀ i∈w.erase x, f i=id i := by
      intro i a
      simp [f,show i≠y by intro h;exact c (h ▸ a)]
    rw [List.map_congr_left h,List.map_id]
  have h : ((y::w.erase x).map f).Perm w := by
    rw [List.map_cons,e,show f y=x by simp [f]]
    exact (List.perm_cons_erase b).symm
  refine ⟨_,by rw [fresh c,eraseWidth t],?_,_,.inl rfl,sourceMixed h.symm.subset m,f,permRatio h⟩
  simpa using h.length_eq

#print axioms fresh
#print axioms repeats
#print axioms eraseWidth
#print axioms splitOne
end HistoryKCost
end Envelope
