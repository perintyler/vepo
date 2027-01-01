import RepeatTrim
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

structure Tight (q : Question ids T) (B i h z j : Nat) : Prop where
  space : Space ids B i h z j
  low : B≤T
  sep : separates q B i h
  small : q.word.eraseDups.length≤2*ids.length

theorem exhaust (d : u.Nodup) (a : u⊆w) (e : w.length≤u.length) : w⊆u := by
  intro x h
  apply Classical.byContradiction
  intro n
  have b : (x::u).Nodup := List.nodup_cons.mpr ⟨n,d⟩
  have := b.length_le_of_subset (l₂:=w) (List.cons_subset.mpr ⟨h,a⟩)
  simp at this
  omega

variable (t : Tight q B i h z j)
include t

theorem keptSize : (ForkExit.kept q B i).length=ids.length := by
  obtain ⟨a,b⟩ := counts t.space t.low t.sep
  have := t.small
  omega

theorem off (r : a∈q.word) (u : a∉ForkExit.kept q B i) :
    ∃ y∈ids, single ids (ForkExit.base q B i) i a y := by
  obtain ⟨v,hv,m,k,e⟩ := select (w:=q.word)
    (fun x y => single ids (ForkExit.base q B i) i y x) t.space.clean (fun _ => rawSolo t.space t.low t.sep)
    (fun _ a _ _ _ _ c d => d.2 _ a c.1)
  have d : (v++ForkExit.kept q B i).Nodup := by
    refine List.nodup_append.mpr ⟨hv,uniqueKept,?_⟩
    rintro y f _ g rfl
    obtain ⟨_,b,c⟩ := e _ f
    exact removedSolo t.space t.low t.sep b c g
  have big : v++ForkExit.kept q B i⊆q.word.eraseDups := fun _ h =>
    List.mem_eraseDups.mpr ((List.mem_append.mp h).elim (fun z => k z) within)
  have b := exhaust d big (by rw [List.length_append,m,keptSize t];have := t.small;omega)
  exact e _ ((List.mem_append.mp (b (List.mem_eraseDups.mpr r))).resolve_right u)

theorem missAt (r : a∈ForkExit.kept q B i) : ∃ y∈ids, ¬ForkExit.hit (ForkExit.base q B i) i a y := by
  obtain ⟨u,hu,m,k,e⟩ := select (w:=ForkExit.kept q B i)
    (fun x y => ¬hit (ForkExit.base q B i) i y x) t.space.clean (fun x _ => omitted t.space t.low t.sep x)
    (fun _ a _ b _ v e f => Classical.byContradiction fun d =>
      (meets t.space t.low t.sep a b d v).elim e f)
  exact e _ (exhaust hu k (by rw [m,keptSize t];omega) r)

#print axioms keptSize
#print axioms off
#print axioms missAt
end ForkWeight
end Envelope
