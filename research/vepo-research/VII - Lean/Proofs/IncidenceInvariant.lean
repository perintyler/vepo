import IncidenceFeasible
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

abbrev Equal (n : Nat) (R E : Graph) := Marks (vis n) (start n R)=Marks (vis n) E

theorem visibleRoute (h : Equal n R E) (s : vis n x) (v : vis n y) (p : Route E x y k) :
    ∃ d≤k, Either n R x y d := by
  obtain ⟨d,t⟩ := nearest p
  have u := Spares.active t s v
  rw [← h] at u
  exact ⟨d,t.2 _ p,classify (bankForm (Nat.le_refl _)) s v u.2.1⟩

theorem two (h : Equal n R E) (p : i<n) (q : j<n) (e : R i j) :
    ∃ z, E (src i) z ∧ E z (dst n j) := by
  have g : Form n R (start n R) := bankForm (Nat.le_refl _)
  have a : Near (start n R) (src i) (dst n j) 2 := by
    refine ⟨realize g (.inr (.inr ⟨i,p,j,q,rfl,rfl,e,rfl⟩)),?_⟩
    intro k r
    rcases classify g (source p) (target q) r with ⟨z,_⟩|⟨_,z,_⟩|⟨_,_,_,_,_,_,_,z⟩ <;>
      simp only [src,dst] at * <;> omega
  have z := Spares.active a (source p) (target q)
  rw [h] at z
  have splitTwo {x y} (r : Route E x y 2) : ∃ i, E x i ∧ E i y := by
    cases r with
    | step u v => cases v with
      | step w g => cases g;exact ⟨_,u,w⟩
  exact splitTwo z.2.1

theorem covered (h : Equal n R E) (p : i<n) (q : j<n)
    (a : E (src i) x) (b : E x (dst n j)) : R i j ∧ ¬vis n x := by
  have t := visibleRoute h (source p) (target q) (.step a (.step b (.self _)))
  constructor
  · obtain ⟨_,_,⟨z,_⟩|⟨_,z,_⟩|⟨k,_,l,_,u,v,w,_⟩⟩ := t
    · unfold src dst at z;omega
    · unfold dst at z;omega
    have := Nat.add_left_cancel u
    have := Nat.add_left_cancel v
    grind
  intro z
  obtain ⟨_,_,g⟩ := visibleRoute h (source p) z (.step a (.self _))
  obtain ⟨_,_,f⟩ := visibleRoute h z (target q) (.step b (.self _))
  simp only [Either,Source,src,dst] at g f
  grind

#print axioms covered
#print axioms two
end Incidence
end Rewire
end Envelope
