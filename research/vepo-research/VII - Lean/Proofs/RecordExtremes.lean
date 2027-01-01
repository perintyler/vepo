import RecordRectangle
namespace CutModel
namespace Alignment
open Records

def delta (t w a b p q : Word) : Int :=
  (dist t (a++(w++b)) : Int)+dist t (p++(w++q))-dist t (a++(w++q))-dist t (p++(w++b))

theorem priceRule (t x : Word) :
    (dist t x : Int)=(t.length : Int)+x.length-2*score t x := by
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve t x
  have := a.length_le
  have h := b.length_le
  unfold dist
  omega

theorem equation (t w a b p q : Word) :
    delta t w a b p q=2*((score t (a++(w++q)) : Int)+score t (p++(w++b))-
      score t (a++(w++b))-score t (p++(w++q))) := by
  simp only [delta,priceRule,List.length_append]
  omega

theorem range (t w a b p q : Word) :
    2 ∣ delta t w a b p q ∧ -2*(limit a b p q : Int)≤delta t w a b p q ∧
      delta t w a b p q≤2*(limit a q p b : Int) := by
  rw [equation]
  have := rectangle t w a b p q
  have e := rectangle t w a q p b
  exact ⟨⟨_,rfl⟩,by omega,by omega⟩

def possible (i : Int) := i= -2 ∨ i=0 ∨ i=2 ∨ i=4 ∨ i=6

theorem triple (t w a b p q : Word) (h : a.length≤1) (k : b.length≤1)
    (f : p.length≤3) (g : q.length≤3) : possible (delta t w a b p q) := by
  have d := range t w a b p q
  unfold limit at d
  unfold possible
  omega

def standard (t : Word) :=
  delta t [some 4] [some 0] [some 1] [some 2,none,none] [some 3,none,none]

theorem image (i : Int) : (∃ t, standard t=i) ↔ possible i := by
  constructor
  · rintro ⟨t,rfl⟩
    apply triple <;> decide
  rintro (rfl|rfl|rfl|rfl|rfl)
  · exact ⟨[some 1,some 2],by decide⟩
  · exact ⟨[],by decide⟩
  · exact ⟨[none],by decide⟩
  · exact ⟨[none,none],by decide⟩
  exact ⟨[some 3,some 2,none,none],by decide⟩

#print axioms range
#print axioms image
end Alignment
end CutModel
