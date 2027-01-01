import IncidenceRich
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
open Classical in
noncomputable def lost (n : Nat) (E : Graph) :=
  (List.range n).filter fun i => decide (¬Has n E i)

theorem mem : i∈lost n E ↔ i<n ∧ ¬Has n E i := by simp [lost]

theorem nodup (n : Nat) (E : Graph) : (lost n E).Nodup :=
  List.nodup_range.sublist List.filter_sublist

theorem grow (r : Thin n R) (h : Equal n R E) (o : One E F y) :
    (lost n F).length≤(lost n E).length+1 := by
  by_cases a : lost n F ⊆ lost n E
  · exact Nat.le_succ_of_le ((nodup _ _).length_le_of_subset a)
  have w : ∃ i∈lost n F, i∉lost n E := by
    apply Classical.byContradiction
    intro b
    exact a fun {i} m => Classical.byContradiction fun t => b ⟨i,m,t⟩
  obtain ⟨i,p,q⟩ := w
  obtain ⟨u,v⟩ := mem.mp p
  have g : Has n E i := Classical.byContradiction fun b => q (mem.mpr ⟨u,b⟩)
  apply (nodup _ _).length_le_of_subset (l₂:=i::lost n E)
  intro j m
  obtain ⟨l,z⟩ := mem.mp m
  by_cases b : Has n E j
  · exact List.mem_cons.mpr (.inl (single r h o l u b g z v))
  exact List.mem_cons_of_mem _ (mem.mpr ⟨l,b⟩)

variable {P : Graph → Prop}

theorem point (r : Thin n R) (h : Equal n R E)
    (w : Track (vis n) B P E F) (a : (lost n E).length≤k) (b : k≤(lost n F).length) :
    ∃ G, Box (vis n) G B ∧ Equal n R G ∧ (lost n G).length=k := by
  induction w with
  | stay l _ => exact ⟨_,l,h,Nat.le_antisymm a b⟩
  | @move E F y l m _ _ o s =>
    by_cases t : (lost n E).length=k
    · exact ⟨_,l,h,t⟩
    have := grow r h o
    exact ⟨_,m,h.trans (sameMarks (future o (cut l) (cut m) s)),by omega⟩
  | @join E G F p _ u v =>
    rcases Nat.le_total k (lost n G).length with z|z
    · exact u h a z
    exact v (h.trans (sameMarks (forget p))) z b

#print axioms point
end Incidence
end Rewire
end Envelope
