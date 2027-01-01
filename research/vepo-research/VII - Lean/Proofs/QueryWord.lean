import HornData
namespace Envelope
namespace Guarded
open Counts Winners Support
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs u xs ys : Word}
  {i j x n k B : Nat} {T U : Table}

abbrev Query := Word → System Nat → Bool

/-- Nonnegative rational vector with a common positive denominator. -/
def RationalPoint (s : Word) (ps : System Nat) :=
  ∃ d : Nat, 0<d ∧ ∃ ys : Word, ∀ p ∈ ps,
    (p.demand : Int)*d ≤ dot p.coeff s ys

def Correct (q : Query) :=
  ∀ s ps, q s ps = true ↔ RationalPoint s ps

def localQuery : Query := fun s ps => (Counts.solve s ps).isSome

def Meets (w : Word) (p : Rule Nat) :=
  (p.demand : Int) ≤ (w.map p.coeff).sum

def All (w : Word) (ps : System Nat) := ∀ p ∈ ps, Meets w p

variable {ps : System Nat} {q : Query}

theorem clear : RationalPoint s ps ↔ ∃ ys, Solves s ys ps := by
  constructor
  · rintro ⟨d,l,y,t⟩
    refine ⟨y,fun p m => ?_⟩
    have a := t p m
    have b := Nat.le_mul_of_pos_right p.demand l
    unfold Holds
    rw [← Int.natCast_mul] at a
    omega
  rintro ⟨y,f⟩
  exact ⟨1,by decide,y,fun p m => by rw [Int.natCast_one,Int.mul_one];exact f p m⟩

theorem verified : Correct localQuery := by
  intro s ps
  rw [clear,localQuery,Counts.exactLaw]

theorem permSum {a b : List Int} (e : a.Perm b) : a.sum = b.sum := by
  induction e with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap => simp only [List.sum_cons];omega
  | trans _ _ ih ij => exact ih.trans ij

theorem queryWord (h : Correct q) :
    q s ps = true ↔ ∃ v : Word, v ⊆ s ∧ All v ps := by
  rw [h,clear]
  constructor
  · rintro ⟨y,a⟩
    refine ⟨expand s y,sub,fun p m => ?_⟩
    unfold Meets
    rw [← dotExpand]
    exact a p m
  rintro ⟨v,m,a⟩
  obtain ⟨y,e⟩ := encode m
  refine ⟨y,fun p t => ?_⟩
  unfold Holds
  rw [dotExpand,permSum (e.map p.coeff)]
  exact a p t

theorem hit (w : Word) (x : Nat) : Meets w (includeID x) ↔ x ∈ w := by
  obtain ⟨ys,e⟩ := encode (show w ⊆ w from fun _ m => m)
  have a := includeLaw (xs:=w) (ys:=ys) (i:=x)
  unfold Holds at a
  rw [dotExpand,permSum (e.map (includeID x).coeff),e.mem_iff] at a
  exact a

theorem add (a : All w ps) (b : All v ps) : All (w++v) ps := by
  intro p m
  have r := a p m
  have t := b p m
  unfold Meets at *
  rw [List.map_append,List.sum_append];omega

#print axioms clear
#print axioms queryWord

end Guarded
end Envelope
