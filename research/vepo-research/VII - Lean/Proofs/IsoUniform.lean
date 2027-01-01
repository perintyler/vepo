import IsoNames
namespace Envelope
namespace HistoryIso
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

variable {f : Nat → Nat}

theorem chain (p : 0<v.length) (r : Ratio u v) (s : Ratio v w) : Ratio u w := by
  intro i
  apply Nat.eq_of_mul_eq_mul_left p
  calc
    _ = w.length*(v.length*u.count i) := by rw [Nat.mul_left_comm]
    _ = u.length*(w.length*v.count i) := by rw [r i,Nat.mul_left_comm]
    _ = _ := by rw [s i,Nat.mul_left_comm]

theorem sameSet (x : u.Nodup) (p : Mixed u) (a : Mixed v)
    (n : Named u f) (r : Ratio (u.map f) v) : Uniform v := by
  have t : (u.map f).Perm v.eraseDups := by
    apply (List.perm_ext_iff_of_nodup (namedMap n x) (Arms.distinct v)).mpr
    intro i
    rw [List.mem_eraseDups]
    exact ⟨fun h => HistoryCover.support r (positive a) h,fun h => onto p r h⟩
  intro i
  rw [← t.count_eq,← t.length_eq]
  exact r i

theorem dedupWidth (w : Word) : width w.eraseDups=width w := nodupWidth (Arms.distinct _)

theorem uniformOf (m : Mixed v) (p : Uniform u) (s : Profile u v) (b : Mixed u) :
    Uniform v := by
  obtain ⟨f,n,r⟩ := s
  have y : Mixed u.eraseDups := mix (Arms.distinct _) (mixedLaw.mpr b)
  have z : Named u.eraseDups f :=
    fun i a j t => n i (List.mem_eraseDups.mp a) j (List.mem_eraseDups.mp t)
  exact sameSet (Arms.distinct _) y m z
    (chain (by simpa using positive b) (push p f) r)

theorem reduced (e : width u=width v) (r : Face u w)
    (p : Mixed w) (a : Ratio (w.map f) v) (t : w≠u) : w=u.eraseDups := by
  have l := supportLe (u:=w) (w:=v) ⟨_,.inl rfl,p,f,a⟩
  obtain ⟨g,rfl⟩ := r.resolve_left t
  apply List.filter_sublist.eq_of_length_le
  exact Nat.le_trans (Nat.le_of_eq e) (Nat.le_trans l (widthLe _))

#print axioms chain
#print axioms sameSet
#print axioms uniformOf
#print axioms reduced
end HistoryIso
end Envelope
