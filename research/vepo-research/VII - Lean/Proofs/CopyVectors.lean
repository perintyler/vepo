import CopyLookup
namespace CutModel
namespace Copies
open Records Alignment

def vector (x y w : Int) : Code := (2*x,2*y,2*(x+y-w))
def plus (a b : Code) : Code := (a.1+b.1,a.2.1+b.2.1,a.2.2+b.2.2)
def total : List Word → Code
  | [] => (0,0,0)
  | t::ts => plus (rowPrice t) (total ts)

theorem addition (x y w u v r : Int) :
    plus (vector x y w) (vector u v r)=vector (x+u) (y+v) (w+r) := by
  simp only [plus,vector,Prod.mk.injEq]
  omega

theorem transform (g h d : Int) :
    Alignment.encode (g,h,d)=vector (1-g) (1-h) d ∧
    (allowed g h d ↔ fits 1 (1-g) (1-h) d) := by
  simp only [Alignment.encode,vector,allowed,inside,fits,band,Prod.mk.injEq]
  omega

theorem one (t : Word) : ∃ x y w, fits 1 x y w ∧ rowPrice t=vector x y w := by
  obtain ⟨g,h,d,a⟩ := hasCode t
  exact ⟨_,_,_,(transform ..).2.mp (bounds _ _ _ _ a),
    ((readCode ..).mpr a).trans (transform ..).1⟩

theorem necessary (ts : List Word) :
    ∃ x y w, fits ts.length x y w ∧ total ts=vector x y w := by
  induction ts with
  | nil => exact ⟨0,0,0,by unfold fits band;decide,rfl⟩
  | cons t ts ih =>
    obtain ⟨x,y,w,a,b⟩ := one t
    obtain ⟨u,v,r,e,f⟩ := ih
    refine ⟨x+u,y+v,w+r,?_,by rw [total,b,f,addition]⟩
    simp only [fits,band,List.length_cons,Int.natCast_add,Int.natCast_one] at *
    omega

theorem produce (x y w : Int) (a : fits 1 x y w) :
    (pick (1-x) (1-y) w).length≤8 ∧
      rowPrice (pick (1-x) (1-y) w)=vector x y w := by
  have c := transform (1-x) (1-y) w
  simp only [show 1-(1-x)=x by omega,show 1-(1-y)=y by omega] at c
  obtain ⟨u,v⟩ := selected _ _ _ (c.2.mpr a)
  exact ⟨u,((readCode ..).mpr v).trans c.1⟩

#print axioms necessary
#print axioms produce
end Copies
end CutModel
