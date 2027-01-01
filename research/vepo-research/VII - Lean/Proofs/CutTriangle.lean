import CutLines
namespace CutModel

theorem opposite (u v : Bool) : (u ^^ v)=true ↔ u≠v := by
  cases u <;> cases v <;> decide

theorem lineLaw (G : List Pair) (D : SetList) (v : Bits) :
    Switchable (residual (price (layout G)) D v) ↔ Bipartite G D := by
  rw [pinLaw,← balance]
  constructor
  · rintro ⟨s,h⟩
    refine ⟨s,?_⟩
    intro e m n a b
    rcases lineKey e with l|l
    · exact (opposite ..).mp (h _ _ _ ⟨a,b,(lineSigns ..).mpr ⟨⟨e,m,l⟩,n,rfl⟩⟩)
    exact Ne.symm ((opposite ..).mp (h _ _ _ ⟨b,a,(lineSigns ..).mpr ⟨⟨e,m,l⟩,Ne.symm n,rfl⟩⟩))
  rintro ⟨s,h⟩
  refine ⟨s,?_⟩
  rintro i j b ⟨a,c,p⟩
  obtain ⟨⟨⟨k,l⟩,m,q⟩,n,rfl⟩ := (lineSigns ..).mp p
  apply (opposite ..).mpr
  rcases lineKey (k,l) with t|t <;> rw [t] at q <;> cases q
  · exact h _ m n a c
  exact Ne.symm (h _ m (Ne.symm n) c a)

def triangle : List Pair := [(0,1),(1,2),(2,0)]

theorem odd : ¬Bipartite triangle [] := by
  rintro ⟨s,h⟩
  have a := h (0,1) (by decide) (by decide) (by decide) (by decide)
  have b := h (1,2) (by decide) (by decide) (by decide) (by decide)
  have c := h (2,0) (by decide) (by decide) (by decide) (by decide)
  simp only at a b c
  cases h0 : s 0 <;> cases h1 : s 1 <;> cases h2 : s 2 <;> simp_all

def gate : Energy := fun x => if x 3 then price (layout triangle) x else 0

theorem gated (v : Bits) : Switchable (residual gate [3] v) ↔ v 3=false := by
  cases e : v 3
  · have a : residual gate [3] v=price [] := by
      funext x
      simp [residual,gate,force,e,price]
    rw [a]
    exact iff_of_true ⟨fun _ => false,(flipLaw ..).mpr (by simp [Colors,signs,keys])⟩ rfl
  have a : residual gate [3] v=residual (price (layout triangle)) [] v := by
    funext x
    simp [residual,gate,force,e,layout,triangle,line,price]
  rw [a,lineLaw]
  simp [odd]

#print axioms lineLaw
#print axioms gated
end CutModel
