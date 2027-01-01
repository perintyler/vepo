import MutualWinners
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

def Compatible (H : Row) (I : Nat → Prop) (u v : Word) :=
  (∀ i, Live H I u i ↔ Live H I v i) ∧
  ∀ i j, Edge H I u i j ∨ Edge H I v i j → EqualAt H u v i j

theorem reverse (h : Compatible H I u v) : Compatible H I v u := by
  refine ⟨fun i => (h.1 i).symm,fun i j e => ?_⟩
  exact (h.2 i j e.symm).symm

theorem middle (a : Over I u) (b : Over I v) (h : Compatible H I u v)
    (o : Over I w) (p : Picks H (u++w) i) (q : Picks H (v++w) j) :
    EqualAt H u v i j := by
  have pi := ((pick p.1).mp p).1
  have qj := ((pick q.1).mp q).1
  have fi := feasible ((h.1 i).mp ⟨w,o,p⟩)
  have fj := feasible ((h.1 j).mpr ⟨w,o,q⟩)
  have ui := join.mpr ⟨(join.mp pi).1,join.mpr ⟨fi,(join.mp pi).2⟩⟩
  have vj := join.mpr ⟨(join.mp qj).1,join.mpr ⟨fj,(join.mp qj).2⟩⟩
  obtain ⟨c,n,g⟩ := attain (realize ui)
  have l := p.1
  have s : Picks H (u++(v++w)) c := ⟨by simp only [List.length_append] at l ⊢;omega,n,g⟩
  have r := (permPick (List.perm_append_comm_assoc u v w)).mp s
  obtain ⟨uc,y⟩ := join.mp (common g.1)
  obtain ⟨vc,wc⟩ := join.mp y
  have f : Edge H I u i c :=
    ⟨⟨w,o,p,join.mpr ⟨uc,wc⟩⟩,⟨v++w,overAppend b o,s,ui⟩⟩
  have t : Edge H I v c j :=
    ⟨⟨u++w,overAppend a o,r,vj⟩,⟨w,o,q,join.mpr ⟨vc,wc⟩⟩⟩
  exact equalTrans (h.2 i c (.inl f)) (h.2 c j (.inr t))

theorem sendWinner (a : Over I u) (b : Over I v) (h : Compatible H I u v)
    (o : Over I w) (g : 2 ≤ v.length) (p : Picks H (u++w) i) : Picks H (v++w) i := by
  obtain ⟨d,t⟩ := (pick p.1).mp p
  have f := join.mpr ⟨feasible ((h.1 i).mp ⟨w,o,p⟩),(join.mp d).2⟩
  obtain ⟨j,n,k⟩ := attain (realize f)
  have q : Picks H (v++w) j := ⟨by simp;omega,n,k⟩
  have e := middle a b h o p q
  have y := t j (join.mpr ⟨feasible ((h.1 j).mpr ⟨w,o,q⟩),(join.mp (common k.1)).2⟩)
  have r := ((pick q.1).mp q).2 i f
  simp only [Before,added,EqualAt] at y r e
  have eq : j=i := by omega
  exact eq ▸ q

theorem exactLaw (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length) :
    OldOnly H I u v ↔ Compatible H I u v := by
  constructor
  · intro t
    have r : OldOnly H I v u := fun w o c => (t w o c).symm
    refine ⟨fun i => by rw [← diagonal,← diagonal];exact ⟨sameEdge t,sameEdge r⟩,?_⟩
    rintro i j (e|e)
    · exact required a b t e
    exact required a b t (sameEdge r e)
  intro h w o i
  exact ⟨sendWinner a b h o g,sendWinner b a (reverse h) o l⟩

#print axioms middle
#print axioms exactLaw
end Competition
end Envelope
