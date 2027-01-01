import PanelTest
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

def bit (es : Edges) (r : Test) :=
  (choose (book es r.word) r.word).any fun t => t.1==r.label && decide (t.2≤r.limit)

theorem restrict (o : Over (visible ids) w) :
    Sum (expose ids es) w c n ↔ Sum (Walk es) w c n := by
  induction w generalizing n with
  | nil => exact Iff.rfl
  | cons x w ih =>
    have i : x∈ids := o x List.mem_cons_self
    have t := fun n => ih (n:=n) (fun _ a => o _ (List.mem_cons_of_mem _ a))
    simp only [Sum,expose,i,true_and] at t ⊢
    simp only [t]

theorem bitLaw (o : Over (visible ids) r.word) :
    bit es r=true ↔ Pass (expose ids es) r ∧ 2≤r.word.length := by
  have e : ∀ i m, Best (expose ids es) r.word i m ↔ Best (Walk es) r.word i m :=
    fun _ _ => by simp only [Best,restrict o]
  simp only [bit,Pass,e]
  cases u : choose (book es r.word) r.word with
  | none =>
    simp only [Option.any_none,Bool.false_eq_true,false_iff]
    rintro ⟨⟨m,p,_⟩,l⟩
    have := (chooseLaw audited).mpr ⟨l,p⟩
    simp [u] at this
  | some t =>
    obtain ⟨i,m⟩ := t
    obtain ⟨l,p⟩ := (chooseLaw audited).mp u
    simp only [Option.any_some,Bool.and_eq_true,beq_iff_eq,decide_eq_true_eq]
    constructor
    · rintro ⟨rfl,d⟩
      exact ⟨⟨m,p,d⟩,l⟩
    rintro ⟨⟨k,q,b⟩,_⟩
    obtain ⟨rfl,rfl⟩ := unique p q
    exact ⟨rfl,b⟩

def Admissible (ids : Word) (r : Test) :=
  Over (visible ids) r.word ∧ 2≤r.word.length

theorem different (p : Positive ids es gs r) :
    Admissible ids r ∧ bit es r ≠ bit gs r := by
  obtain ⟨⟨o,l,t⟩,f⟩ := p
  refine ⟨⟨o,l⟩,fun e => ?_⟩
  have y : bit es r=true := (bitLaw o).mpr ⟨⟨_,t,Nat.le_refl _⟩,l⟩
  exact f ((bitLaw o).mp (e ▸ y)).1

theorem constant (p : Admissible ids r) (v : Interval.Equivalent ids es gs) :
    bit es r=bit gs r := by
  rw [Bool.eq_iff_iff,bitLaw p.1,bitLaw p.1]
  simp only [Pass,v _ p.1 p.2 _ _]

#print axioms bitLaw
#print axioms constant
end Panel
end Envelope
