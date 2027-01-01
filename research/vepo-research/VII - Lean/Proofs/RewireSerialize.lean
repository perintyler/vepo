import RewireToggle
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

variable {P : Graph → Prop}

def Closed (P : Graph → Prop) :=
  ∀ E F y, One E F y → P E → P F → ∀ G, Sub G (union E F) → P G

theorem closedDAG : Closed DAG := by
  intro A C _ o s t D g i k p
  exact unionDAG o s t _ _ (subset p g)

theorem serialize (h : Closed P) : Track I B P E F ↔ Toggles I B P E F := by
  refine ⟨fun p => ?_,rowsOfEdges⟩
  induction p with
  | stay a b => exact .stay a b
  | join _ _ a b => exact .join a b
  | @move A C z a b u v o s =>
    have q := (full (cut a) (cut b) (units _ _) (units _ _)).mp s
    have r := unionPure o q
    have w : Box I (union A C) B := by
      refine ⟨a.1,?_⟩
      rintro i j (t|t)
      · exact a.2 _ _ t
      exact b.2 _ _ t
    have good := h _ _ _ o u v
    refine .join (toggleSweep (fun _ e _ => (unionLeft o _ e _).symm)
      (fun _ _ t => Or.inl t) w r good)
      (.back (toggleSweep (fun _ e _ => (unionRight o _ e _).symm)
        (fun _ _ t => Or.inr t) w ?_ good))
    exact fun x t l j k => (q x t l j k).symm.trans (r x t l j k)

theorem edgeLaw (a : Box I E B) (b : Box I F B) :
    Toggles I (B*B) (fun G => DAG E ∧ DAG F → DAG G) E F ↔ Marks I E=Marks I F := by
  refine ⟨fun p => sameMarks (forget (rowsOfEdges p)),fun s => ?_⟩
  have h : Closed (fun G => DAG E ∧ DAG F → DAG G) :=
    fun A C z o u v D g t => closedDAG A C z o (u t) (v t) D g
  exact (serialize h).mp (uncount ((quadratic a b).mpr s))

#print axioms serialize
#print axioms edgeLaw
end Rewire
end Envelope
