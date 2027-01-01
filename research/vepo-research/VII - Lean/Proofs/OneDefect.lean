import PinTree
namespace Pins

def turn (m i : Nat) := if i+1=m then 0 else i+1
def cycle (m : Nat) : Graph Nat := (List.range m).map (fun i => (i,turn m i))
def alt (b : Bool) (i : Nat) := if i%2=0 then b else !b

theorem flip (b : Bool) (i : Nat) : alt b (i+1) = !(alt b i) := by
  unfold alt
  split <;> split <;> first | omega | simp

def mark (d : Nat) (b : Bool) : Input Nat :=
  fun i => if i ≤ d then alt b i else !(alt b i)

variable {m i d : Nat}

theorem unique (odd : m%2=1) (l : i < m) (u : d < m) (b : Bool) :
    mark d b i = mark d b (turn m i) ↔ i=d := by
  by_cases e : i+1=m
  · have ev : i%2=0 := by omega
    have h : (i ≤ d) ↔ i=d := by omega
    cases b <;> simp [turn,e,mark,alt,ev,h]
  · simp only [turn,e,↓reduceIte,mark,flip]
    by_cases a : i=d
    · subst i; simp
    by_cases h : i < d
    · simp [show i ≤ d by omega,show i+1 ≤ d by omega,a]
    · simp [show ¬i ≤ d by omega,show ¬i+1 ≤ d by omega,a]

theorem small (odd : m%2=1) (u : d < m) (b : Bool) :
    defect (cycle m) (mark d b) ≤ 1 := by
  classical
  unfold defect count cycle
  rw [List.filter_map,List.length_map]
  refine List.Nodup.length_le_of_subset (l₂:=[d]) (List.nodup_range.sublist List.filter_sublist) ?_
  intro i a
  obtain ⟨t,p⟩ := List.mem_filter.mp a
  simp only [Function.comp_def,decide_eq_true_eq] at p
  exact List.mem_singleton.mpr ((unique odd (List.mem_range.mp t) u b).mp p)

theorem positive {R : Input Nat → Prop} :
    1 ≤ credit (cycle m) R ↔ ∃ i, i < m ∧ Fixed R (i,turn m i) := by
  classical
  unfold credit count cycle
  rw [List.filter_map,List.length_map]
  change 0 < _ ↔ _
  simp [List.length_filter_pos_iff,Function.comp_def]

theorem distinguish {e : Nat} {b c : Bool} (odd : m%2=1) (u : d < m) (v : e < m)
    (p : 1 ≤ common (cycle m) (mark d b) (mark e c)) : d=e ∧ b=c := by
  obtain ⟨i,t,z,h⟩ := positive.mp p
  obtain ⟨a,r⟩ := h _ (.inl rfl)
  obtain ⟨w,s⟩ := h _ (.inr rfl)
  have f := (unique odd t u b).mp (a.trans r.symm)
  have g := (unique odd t v c).mp (w.trans s.symm)
  have eq := a.trans w.symm
  subst d
  subst e
  refine ⟨rfl,?_⟩
  simp [mark,alt] at eq
  split at eq <;> simp_all

theorem cycleFamily (odd : m%2=1) : Family (cycle m) 1 (2*m) := by
  refine ⟨fun i => mark (i.val/2) (decide (i.val%2=1)),
    fun i => small odd (by omega) _,?_⟩
  intro i j h
  obtain ⟨e,v⟩ := distinguish (d:=i.val/2) (e:=j.val/2) odd (by omega) (by omega) h
  simp at v
  omega

#print axioms cycleFamily
end Pins
