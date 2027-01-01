import CopyLipschitz
namespace CutModel
namespace Transport
open Allocation

theorem nearest (vs : List Nat) (es : List Lot) (v : Volume) (a : vs.Nodup)
    (h : domain vs es) :
    ∃ w, plan es w ∧ distance vs v w= -(decideBudget vs es v).margin := by
  have g : ∀ e∈es, good e := fun _ m => (h _ m).1
  have e : floorAt (decideBudget vs es v).margin vs (expand es) (left es v) (right es v) :=
    (strongest ..).2
  obtain ⟨d,f,p,q,r⟩ := recover _ a (ports vs es h) e
  have b := (expandLaw _ _ _ g).mp r
  have z : room es (add (left es v) d) (add (right es v) f) := by
    intro i
    specialize p i
    simp only [add,left,right]
    omega
  obtain ⟨w,m,n⟩ := backward g z b
  have u := upper vs v w d f p (by
    intro i
    specialize n i
    simp only [add,left,right] at n
    omega)
  exact ⟨w,m,Int.le_antisymm (Int.le_trans u q) (lower vs es v w a h m)⟩

theorem distanceLaw (vs : List Nat) (es : List Lot) (v : Volume) (k : Int)
    (a : vs.Nodup) (h : domain vs es) :
    (∃ w bs, documents es w bs ∧ distance vs v w≤k) ↔
      -(decideBudget vs es v).margin≤k := by
  constructor
  · rintro ⟨w,bs,p,r⟩
    exact Int.le_trans (lower vs es v w a h (Allocation.decode _ _ _ p)) r
  intro u
  obtain ⟨w,m,n⟩ := nearest vs es v a h
  obtain ⟨bs,p,_⟩ := writeFiles es w m
  exact ⟨w,bs,p,Int.le_trans (Int.le_of_eq n) u⟩

#print axioms nearest
#print axioms distanceLaw
end Transport
end CutModel
